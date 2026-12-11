import hec.heclib.dss.HecDss;
import hec.io.TimeSeriesContainer;
import java.util.DoubleSummaryStatistics;
import java.util.Locale;

/** Read distributed hourly records with the HEC-DSS library bundled with ResSim. */
class ReadFlows {
    public static void main(String[] args) throws Exception {
        HecDss file = HecDss.open(args[0]);
        try {
            for (Object key : file.getCatalogedPathnames()) {
                String path = key.toString();
                if (!path.startsWith("//Sayers-Pool/Flow-OUT/") || !path.contains("/1Hour/")) {
                    continue;
                }
                TimeSeriesContainer series = (TimeSeriesContainer) file.get(path);
                DoubleSummaryStatistics stats = new DoubleSummaryStatistics();
                for (int i = 0; i < series.numberValues; i++) {
                    double value = series.values[i];
                    if (!Double.isFinite(value) || value < 0 || !"cfs".equals(series.units)) {
                        throw new IllegalArgumentException("Invalid flow or units in " + path);
                    }
                    stats.accept(value);
                }
                System.out.printf(Locale.ROOT, "FLOW\t%s\t%d\t%.15g\t%.15g\t%.15g%n",
                    path, stats.getCount(), stats.getSum(), stats.getMin(), stats.getMax());
            }
        } finally {
            file.close();
        }
    }
}
