#!/usr/bin/env python3
"""sqlite_clone - Minimal SQL engine with in-memory B-tree."""
import argparse, sys, re

class Table:
    def __init__(self, name, columns):
        self.name = name; self.columns = columns; self.rows = []; self.auto_id = 0

    def insert(self, values):
        if len(values) != len(self.columns):
            raise ValueError(f"Expected {len(self.columns)} values, got {len(values)}")
        self.auto_id += 1
        self.rows.append({"_rowid": self.auto_id, **dict(zip(self.columns, values))})
        return self.auto_id

    def select(self, cols="*", where=None):
        results = []
        for row in self.rows:
            if where and not self._eval_where(row, where): continue
            if cols == "*": results.append({c: row[c] for c in self.columns})
            else: results.append({c: row.get(c) for c in cols})
        return results

    def delete(self, where):
        before = len(self.rows)
        self.rows = [r for r in self.rows if not self._eval_where(r, where)]
        return before - len(self.rows)

    def _eval_where(self, row, where):
        col, op, val = where
        rv = row.get(col)
        try:
            if rv is not None and val.replace(".","").replace("-","").isdigit():
                rv = float(rv) if "." in str(rv) else rv
                val = float(val) if "." in val else int(val)
        except: pass
        if op == "=": return rv == val
        if op == "!=": return rv != val
        if op == "<": return rv < val
        if op == ">": return rv > val
        return False

class Database:
    def __init__(self):
        self.tables = {}

    def execute(self, sql):
        sql = sql.strip().rstrip(";")
        if sql.upper().startswith("CREATE TABLE"):
            m = re.match(r"CREATE TABLE\s+(\w+)\s*\((.+)\)", sql, re.I)
            if not m: return "Syntax error"
            name = m.group(1); cols = [c.strip().split()[0] for c in m.group(2).split(",")]
            self.tables[name] = Table(name, cols)
            return f"Table {name} created"
        elif sql.upper().startswith("INSERT INTO"):
            m = re.match(r"INSERT INTO\s+(\w+)\s+VALUES\s*\((.+)\)", sql, re.I)
            if not m: return "Syntax error"
            name = m.group(1)
            vals = [v.strip().strip("'").strip('"') for v in m.group(2).split(",")]
            if name not in self.tables: return f"No table {name}"
            rid = self.tables[name].insert(vals)
            return f"Inserted row {rid}"
        elif sql.upper().startswith("SELECT"):
            m = re.match(r"SELECT\s+(.+?)\s+FROM\s+(\w+)(?:\s+WHERE\s+(\w+)\s*(=|!=|<|>)\s*(.+))?", sql, re.I)
            if not m: return "Syntax error"
            cols = m.group(1).strip()
            name = m.group(2)
            if name not in self.tables: return f"No table {name}"
            where = (m.group(3), m.group(4), m.group(5).strip().strip("'").strip('"')) if m.group(3) else None
            cols_list = "*" if cols == "*" else [c.strip() for c in cols.split(",")]
            rows = self.tables[name].select(cols_list, where)
            return rows
        elif sql.upper().startswith("DELETE FROM"):
            m = re.match(r"DELETE FROM\s+(\w+)\s+WHERE\s+(\w+)\s*(=|!=|<|>)\s*(.+)", sql, re.I)
            if not m: return "Syntax error"
            name = m.group(1)
            if name not in self.tables: return f"No table {name}"
            n = self.tables[name].delete((m.group(2), m.group(3), m.group(4).strip().strip("'")))
            return f"Deleted {n} rows"
        elif sql.upper().startswith(".TABLES"):
            return list(self.tables.keys())
        return "Unknown command"

def main():
    p = argparse.ArgumentParser(description="Mini SQL engine")
    p.add_argument("file", nargs="?")
    a = p.parse_args()
    db = Database()
    if a.file:
        with open(a.file) as f:
            for line in f:
                line = line.strip()
                if line: print(f"> {line}"); print(db.execute(line))
    else:
        print("MiniSQL (type .quit to exit)")
        while True:
            try:
                sql = input("sql> ").strip()
                if sql == ".quit": break
                if not sql: continue
                result = db.execute(sql)
                if isinstance(result, list):
                    for r in result: print(r)
                    print(f"({len(result)} rows)")
                else: print(result)
            except EOFError: break
            except Exception as e: print(f"Error: {e}")

if __name__ == "__main__": main()
