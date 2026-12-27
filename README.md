# Apache Access Log Summary

Summarize local Apache combined access log records by status, request path, client address, and numeric response bytes. Malformed lines are reported with line numbers. Log contents stay local; no network access is performed.

Quoted fields support Apache's backslash escaping for literal quotes and backslashes.

```powershell
python apache_access_log_summary.py access.log
```

Exit status is 1 if malformed lines exist, 0 otherwise, and 2 for input errors. Requires Python 3.10+.

Run tests with `python -m unittest discover -s tests -v`.
