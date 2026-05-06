function Table({ columns, minWidth = 680, className = "", children }) {
  return (
    <div className="ui-table-wrap">
      <table className={["ui-table", className].filter(Boolean).join(" ")} style={{ minWidth }}>
        <thead>
          <tr>
            {columns.map((column) => (
              <th key={column.key ?? column.label} scope="col">
                {column.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>{children}</tbody>
      </table>
    </div>
  );
}

export default Table;