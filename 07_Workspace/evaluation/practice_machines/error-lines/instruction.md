The directory /app/logs holds log files of several services, some of them in subdirectories. Every line of a log begins with a time stamp such as 2031-04-07T09:15:02.

Make a file /app/errors.txt that holds every line with the word ERROR from all files under /app/logs whose names end in .log, sorted by time stamp, the earliest first. Files with other endings do not count. Then make a gzip-compressed tar archive /app/logs.tar.gz that holds the directory logs with everything in it.
