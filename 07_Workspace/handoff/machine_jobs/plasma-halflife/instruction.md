/app/data/plasma.csv holds drug concentrations in the plasma of eight people after one dose. "<5" means that the value was too low to be measured, and such samples are left out of every calculation.
Work out for each person:
- half_life_h: the elimination half-life in hours, from an ordinary least-squares line through the natural logarithm of the concentration against time, over all measurable samples taken 4 hours after the dose or later
- auc_last: the area under the concentration curve from the first to the last measurable sample in ng·h/ml, by the linear trapezoidal rule
Write /app/results/pk.json: {"subjects": {"S01": {"half_life_h": number, "auc_last": number}, ...}, "geometric_mean_half_life_h": number}. Every number has to be right to within 1 percent.
