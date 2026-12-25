The file /app/orders.csv lists orders. Its columns are id, customer, amount and status.

Write a script /app/report.py that prints, for every customer who has at least one order with the status paid, the sum of the amounts of their paid orders: one line per customer in the form `customer,total`, the total with two decimals, the largest total first. Then run it and save what it prints as /app/report.csv.
