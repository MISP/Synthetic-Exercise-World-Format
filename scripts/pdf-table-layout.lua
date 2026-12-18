-- Size linked cells by their visible contents, since image and audio URLs
-- otherwise take space away from neighboring columns on paper.
local linked_tables = {
  ['Map or diagram'] = {0.42, 0.58},
  ['Flag'] = {0.22, 0.21, 0.17, 0.40},
}

function Table(table)
  local header = table.head.rows[1]
  if not header then return end
  local first_cell = header.cells[1]
  if not first_cell then return end
  local widths = linked_tables[pandoc.utils.stringify(first_cell.contents)]
  if header.cells[2] and pandoc.utils.stringify(header.cells[2].contents) == "Say it aloud" then
    widths = {0.28, 0.41, 0.31}
  end
  local columns = table.colspecs
  if not widths or #widths ~= #columns then return end
  for index, width in ipairs(widths) do
    columns[index][2] = width
  end
  table.colspecs = columns
  return table
end
