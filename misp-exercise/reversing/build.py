"""Build and check the NACRE-04 player and instructor kits on Linux x86-64."""

import csv
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "build"
FLAGS = ["-std=c11", "-Wall", "-Wextra", "-Werror"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def catalogue():
    records = {}
    for slug in ("malware-tools", "campaigns", "cyber-incidents", "dns", "vulnerabilities"):
        cluster = ROOT / "extensions" / slug / "clusters" / f"exercise-world-{slug}.json"
        for row in read(cluster)["values"]:
            code = row["value"].split()[0]
            require(code not in records, f"Duplicate ID {code}")
            records[code] = row
    return records


def targets(record, role):
    return {link["dest-uuid"] for link in record["related"] if link["type"] == role}


def field(record, key):
    value, = record["meta"][key]
    return value


def reference(records, player):
    patterns = {row["meta"]["external_id"]: row["value"].rsplit(" - ", 1)[0]
                for row in read(ROOT / "relationships/attack.json")["values"]}
    lines = ["# Family reference", "", "Use after recovering the event types in the binary.", "",
             "| Family | Catalogue techniques | Campaigns |", "|---|---|---|"]
    families = {k: v for k, v in records.items() if k.startswith("MF")}
    for code, family in sorted(families.items()):
        ids = family["meta"]["technique-id"]
        names = ", ".join(f"{key} {patterns[key]}" for key in ids)
        campaigns = sorted(k for k, v in records.items()
                           if k.startswith("NC-") and v["uuid"] in targets(family, "used-by"))
        lines.append(f'| {family["value"]} | {names} | {", ".join(campaigns)} |')
    lines += ["", "## Context for cases 09 and 10", "",
              "Use these independent reports only after listing all families that fit each pair of techniques.", "",
              "- Case 09 concerns Northwind Farms and a campaign that also lists Larch Index.",
              "- Case 10 comes from the later Oris Vale Analytics reporting window.", ""]
    for code in ("MF01", "MF11"):
        family = records[code]
        linked = targets(family, "used-by")
        evidence = sorted(v["value"] for k, v in records.items()
                          if k.startswith("SV") and v["uuid"] in linked)
        campaigns = {v["uuid"] for k, v in records.items() if k.startswith("NC-")} & linked
        tools = sorted(v["value"] for k, v in records.items()
                       if k.startswith("TL") and campaigns & targets(v, "used-by"))
        lines.append(f'- {code} · {", ".join(evidence + tools)}')
    lines += ["", "## Campaign evidence for case 14", ""]
    for code in ("NC-26", "NC-36"):
        campaign = records[code]
        lines.append(f'- {campaign["value"]} · {", ".join(campaign["meta"]["technique-id"])}')
    lines += ["", "ATT&CK names and identifiers come from MITRE via the project’s pinned MISP Galaxy subset.",
              "MITRE ATT&CK is a registered trademark of The MITRE Corporation.",
              "See [MITRE’s terms of use](https://attack.mitre.org/resources/terms-of-use/)."]
    (player / "reference.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return set(families)


def context(num, case, records):
    family = records[case["family"]]
    techniques = set(family["meta"]["technique-id"])
    lines = [f'## Case {num} · {family["value"]}', "",
             f'**Rows** {", ".join(map(str, case["rows"]))}  ',
             f'**Family UUID** `{family["uuid"]}`', "", case["finding"], ""]
    covered = set()
    for incident_id in case["incidents"]:
        incident = records[incident_id]
        campaign = records[field(incident, "campaign-id")]
        subject, = targets(incident, "examines")
        require(incident["uuid"] in targets(family, "references")
                and family["uuid"] in targets(incident, "associated-with")
                and campaign["uuid"] in targets(incident, "part-of")
                and campaign["uuid"] in targets(family, "used-by")
                and subject in targets(family, "examines") & targets(campaign, "targets"),
                f"Case {num} has inconsistent incident evidence")
        overlap = techniques & set(campaign["meta"]["technique-id"])
        covered.update(overlap)
        subject_name = next(row["value"] for row in records.values() if row["uuid"] == subject)
        lines += [f'- {incident["value"]} ({field(incident, "incident-date")})',
                  f'  - {campaign["value"]} · shared IDs {", ".join(sorted(overlap))}',
                  f'  - {subject_name} · {field(incident, "dns-status")}. {field(incident, "dns-observation")}']
    require(covered == techniques, f"Case {num} has incomplete campaign coverage")
    return lines + [""]


def resolver_brief(cases, records):
    advisory = records["GCVE-65534-2025-00013"]
    lines = ["# Second briefing · Cases 11 and 12", "",
             "Read after submitting both sets of rows. These records come from the Nacre register. "
             "The event tables in the puzzles are independent teaching examples.", "",
             f'## {advisory["value"]} · {field(advisory, "published-date")}', "",
             field(advisory, "supplier-notice"), ""]
    for num in ("11", "12"):
        case = cases[num]
        incident_id, = case["incidents"]
        incident = records[incident_id]
        subject, = targets(incident, "examines")
        deployed = incident_id == field(advisory, "deployment-incident")
        require(incident["uuid"] in targets(advisory, "references")
                and advisory["uuid"] in targets(records[case["family"]], "mentions")
                and deployed == (subject in targets(advisory, "observed-at")),
                f"Case {num} does not match the resolver review")
        version = field(advisory, "affected-version" if deployed else "comparison-version")
        evidence = field(advisory, "deployment-evidence" if deployed else "comparison-evidence")
        resolver = next(row["value"] for row in records.values() if row["uuid"] == subject)
        lines += [f'### Case {num} · {incident_id} · {field(incident, "campaign-id")}', "",
                  field(incident, "dns-observation"), "", f"**{resolver} · {version}**", "", evidence, ""]
    lines += ["Which operator can confirm exposure? Does either case establish who changed the library "
              "or why validation slowed? Identify a separate recovery check for the exposed operator."]
    return "\n".join(lines) + "\n"


def compile_case(num, case, player, temp):
    source = f"case-{num}.c"
    binary = player / "bin" / f"case-{num}"
    flags = ["gcc", *FLAGS, "-O0" if int(num) <= 4 else "-Og" if int(num) <= 8 else "-O1"]
    for instructor in (False, True):
        dest = temp / "verify" if instructor else binary
        mode = ["-DINSTRUCTOR"] if instructor else []
        subprocess.run([*flags, *mode, "main.c", source, "-o", dest], cwd=HERE / "src", check=True)
        output = subprocess.check_output([dest], text=True, timeout=5).strip()
        if instructor:
            actual = [int(i) for i in output.split()]
            require(actual == case["rows"], f"Case {num} selected {actual}")
        else:
            require(output.startswith(f'NACRE-04 / {len(case["rows"])} of '), f"Case {num} count")
    return hashlib.sha256(binary.read_bytes()).hexdigest()


def build():
    require(platform.system() == "Linux" and platform.machine() == "x86_64", "Use Linux x86-64")
    records, cases = catalogue(), read(HERE / "instructor.json")
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder)
        player, instructor = temp / "player", temp / "instructor"
        (player / "bin").mkdir(parents=True)
        instructor.mkdir()
        families = reference(records, player)
        require(sorted(c["family"] for c in cases.values()) == sorted(families),
                "Expected one case per family")
        require({f"case-{num}.c" for num in cases} == {p.name for p in (HERE / "src").glob("case-*.c")},
                "Case sources and key do not match")
        for kit in (player, instructor):
            shutil.copyfile(ROOT / "LICENSE", kit / "LICENSE")
            shutil.copyfile(HERE / "NOTICE.md", kit / "NOTICE.md")
        shutil.copyfile(HERE / "player.md", player / "README.md")
        shutil.copyfile(HERE / "README.md", instructor / "README.md")
        (instructor / "src").mkdir()
        for source in (HERE / "src").glob("*.[ch]"):
            shutil.copyfile(source, instructor / "src" / source.name)
        answers = ["# NACRE-04 · Instructor key", "", "Rows use one-based numbering. "
                   "Campaign references provide exercise context. The traces are invented.", ""]
        hints = ["# Optional hints", ""]
        sums = []
        with (player / "worksheet.csv").open("w", newline="", encoding="utf-8") as stream:
            sheet = csv.writer(stream)
            sheet.writerow(["case", "rows", "selection rule", "rejected row and reason", "techniques",
                            "family candidates", "confidence and limits"])
            for num, case in cases.items():
                digest = compile_case(num, case, player, temp)
                sums.append(f"{digest}  bin/case-{num}")
                answers.extend(context(num, case, records))
                hints.append(f'- **{num}** {case["hint"]}')
                sheet.writerow([f"case-{num}"] + [""] * 6)
        advisory = records["GCVE-65534-2025-00013"]
        answers += ["## Resolver debrief", "", field(advisory, "dns-review"), "",
                    f'Verified replacement · {field(advisory, "fixed-version")}.',
                    field(advisory, "recovery-check"), ""]
        (player / "second-brief.md").write_text(resolver_brief(cases, records), encoding="utf-8")
        (player / "hints.md").write_text("\n".join(hints) + "\n", encoding="utf-8")
        (player / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
        (instructor / "key.md").write_text("\n".join(answers), encoding="utf-8")
        OUT.mkdir(exist_ok=True)
        for kit in (player, instructor):
            print(shutil.make_archive(str(OUT / f"nacre-04-{kit.name}"), "zip", kit))
        print(f"Verified {len(cases)} cases and {len(families)} families")


if __name__ == "__main__":
    build()
