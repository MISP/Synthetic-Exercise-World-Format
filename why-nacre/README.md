# Why use a synthetic world?

At 09:05 UTC, the dispatch queue at [Delta Port](../misp-exercise/README.md) stops moving. A team suspects a threat actor. At 09:30, a maintenance record offers another explanation. What should the team tell its partners now? Which part of its earlier assessment should it revise?

The port, the countries and the suspected actor are fictional. The decisions are familiar to anyone who shares cyber threat intelligence (CTI). Nacre gives trainers, analysts and standards authors a common setting in which to practise those decisions and explain them to others.

## Keep the discussion on the evidence

Naming a real country in an attribution example can turn a discussion about confidence into a dispute over who was responsible. Even a sample report in a technical standard can look like an allegation against a real organisation.

With Nacre, participants from different jurisdictions can examine the same claim without asking a partner to endorse a position on a real incident. In the [attribution exercises](../extensions/attribution-assessments/README.md), two publishers can disagree. Teams can compare their sources, record uncertainty and explain why a new report changed their view.

## Practise sharing without disclosing sensitive details

A port exercise needs enough detail for a decision. A neighbouring country might need to arrange another berth, while a second partner needs to know why a manifest is late. Neither decision requires an operator to disclose its real suppliers, internal systems or emergency contacts.

The [transport network](../extensions/transport/README.md) and [response teams](../extensions/response-teams/README.md) give the group a shared set of routes and responsibilities. A facilitator can ask which facts belong in a partner update, which should stay with the investigating team and who should receive a correction. That makes it possible to rehearse cross-border coordination even when participants have different confidentiality obligations.

## Make examples reusable across tools and standards

A standards author can use the same country, company and incident in a schema example, a taxonomy guide and a training exercise. Readers can then follow one record from a written example into a tool. Implementers can also agree on a specific [dataset revision](../README.md#integrating-the-dataset) and compare results.

For example, the [country code table](../geography/README.md#country-codes) identifies Ilyndor as `XI`, `XIL` and `907`. Ask two tools to import the table and resolve each code. Do all three lookups return the same country UUID? Does an export still point to that UUID after another tool imports it?

A shared example gives a parser test a reproducible input and an expected result. If the tools disagree, their authors can publish the example, discuss how each interpreted the specification and run the test again after a correction. Other teams can reuse that same case in a conformance suite or a classroom without needing access to a private incident report.
