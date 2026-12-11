import hec.heclib.dss.HecDss;
import hec.io.TimeSeriesContainer;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;

/** Read or erase just the two physical DSS records for the selected outlet. */
class OutletRecords {
    public static void main(String[] args) throws Exception {
        if (args.length != 3 || !java.util.Set.of("read", "erase").contains(args[0])) {
            throw new IllegalArgumentException("Use read or erase with a scratch simulation file");
        }
        var dss = HecDss.open(Path.of(args[1]).toRealPath().toString());
        try (var report = java.nio.file.Files.newBufferedWriter(Path.of(args[2]))) {
            var paths = new ArrayList<String>();
            for (Object entry : dss.getCatalogedPathnames()) {
                String name = entry.toString();
                if (name.startsWith("//Sayers-Pool/Flow-OUT/") && name.endsWith("/1Hour/NoDSOps---0/")) {
                    paths.add(name);
                }
            }
            Collections.sort(paths);
            report.write("RECORD_COUNT\t" + paths.size() + "\n");
            if ("erase".equals(args[0])) {
                if (!paths.equals(java.util.List.of(
                    "//Sayers-Pool/Flow-OUT/01Dec1993/1Hour/NoDSOps---0/",
                    "//Sayers-Pool/Flow-OUT/01Nov1993/1Hour/NoDSOps---0/"))) {
                    throw new IllegalStateException("Unexpected original outlet records");
                }
                report.write("ERASE_STATUS\t" + dss.delete(paths.toArray(new String[0])) + "\n");
            } else {
                for (String path : paths) {
                    var row = (TimeSeriesContainer) dss.get(path);
                    if (!"cfs".equals(row.units)) throw new IllegalStateException("Unexpected flow units");
                    for (int i = 0; i < row.numberValues; i++) {
                        if (!Double.isFinite(row.values[i]) || row.values[i] < 0) {
                            throw new IllegalStateException("Invalid outlet flow");
                        }
                        report.write("POINT\t" + row.times[i] + "\t" + Double.toHexString(row.values[i]) + "\n");
                    }
                }
            }
        } finally {
            dss.close();
        }
    }
}
