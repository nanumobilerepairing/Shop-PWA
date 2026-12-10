import { flexRender, getCoreRowModel, useReactTable } from "@tanstack/react-table";
import { Skeleton } from "../Skeleton/Skeleton";
import "./DataTable.css";

export function DataTable({
  data = [],
  columns = [],
  loading = false,
  renderMobileCard,
  emptyState = null,
  onRowClick,
}) {
  const table = useReactTable({
    data,
    columns,
    getCoreRowModel: getCoreRowModel(),
  });

  if (loading) {
    return (
      <div className="nanu-table-loading card">
        <Skeleton height={44} />
        <Skeleton height={44} />
        <Skeleton height={44} />
        <Skeleton height={44} />
      </div>
    );
  }

  if (!data.length) {
    return emptyState || null;
  }

  return (
    <div className="nanu-datatable">
      <div className="nanu-table-desktop card">
        <div className="nanu-table-scroll">
          <table className="nanu-table">
            <thead>
              {table.getHeaderGroups().map((group) => (
                <tr key={group.id}>
                  {group.headers.map((header) => (
                    <th key={header.id}>
                      {header.isPlaceholder
                        ? null
                        : flexRender(header.column.columnDef.header, header.getContext())}
                    </th>
                  ))}
                </tr>
              ))}
            </thead>
            <tbody>
              {table.getRowModel().rows.map((row) => (
                <tr
                  key={row.id}
                  onClick={onRowClick ? () => onRowClick(row.original) : undefined}
                  className={onRowClick ? "is-clickable" : ""}
                >
                  {row.getVisibleCells().map((cell) => (
                    <td key={cell.id}>
                      {flexRender(cell.column.columnDef.cell, cell.getContext())}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {renderMobileCard && (
        <div className="nanu-table-mobile">
          {data.map((item, idx) => (
            <div key={item.id || idx}>{renderMobileCard(item)}</div>
          ))}
        </div>
      )}
    </div>
  );
}
