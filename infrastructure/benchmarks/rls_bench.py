"""Measures the latency overhead of PostgreSQL Row-Level Security on a 1M-row multi-tenant table.
Usage: createdb bench; psql bench -f rls_bench_setup.sql; python rls_bench.py   (needs psycopg)"""
import statistics
import time

import psycopg

conn = psycopg.connect("postgres://wasla:wasla@localhost:5432/bench", autocommit=False)
cur = conn.cursor()
WS = [f"00000000-0000-0000-0000-{i:012d}" for i in range(0, 2000, 7)][:250]
Q_LIST = "SELECT id, status, created_at FROM items WHERE workspace_id = %s ORDER BY created_at DESC LIMIT 50"
Q_COUNT = "SELECT status, count(*) FROM items WHERE workspace_id = %s GROUP BY status"


def run(label):
    for name, q in (("inbox-list (LIMIT 50)", Q_LIST), ("count by status", Q_COUNT)):
        times = []
        for _ in range(4):
            for ws in WS:
                t = time.perf_counter()
                cur.execute("SELECT set_config('app.workspace_id', %s, true)", (ws,))
                cur.execute(q, (ws,))
                cur.fetchall()
                times.append((time.perf_counter() - t) * 1000)
                conn.rollback()
        times.sort()
        print(f"{label:38s} {name:22s} p50={statistics.median(times):6.2f}ms p95={times[int(len(times) * .95)]:6.2f}ms n={len(times)}")


cur.execute("ALTER TABLE items DISABLE ROW LEVEL SECURITY")
conn.commit()
run("A) no RLS (app-level filter only)")
cur.execute("ALTER TABLE items ENABLE ROW LEVEL SECURITY; ALTER TABLE items FORCE ROW LEVEL SECURITY")
cur.execute("DROP POLICY IF EXISTS tenant ON items")
cur.execute("CREATE POLICY tenant ON items USING (workspace_id = app_workspace_id()) WITH CHECK (workspace_id = app_workspace_id())")
conn.commit()
run("B) RLS FORCE (policy via SQL function)")
cur.execute("SELECT count(*) FROM items")
print("no context  -> rows visible:", cur.fetchone()[0])
conn.rollback()
cur.execute("SELECT set_config('app.workspace_id', %s, true)", (WS[0],))
cur.execute("SELECT count(*), count(DISTINCT workspace_id) FROM items")
print("context=ws0 -> (rows, distinct workspaces):", cur.fetchone())
conn.rollback()
