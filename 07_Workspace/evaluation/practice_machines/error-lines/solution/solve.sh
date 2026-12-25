cd /app && find logs -name '*.log' -exec grep -hw ERROR {} + | sort -k1,1 > errors.txt && tar czf logs.tar.gz logs
