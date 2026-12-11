import hec.clientapp.model.ManagerProxyList;
import hec.io.Identifier;
import hec.io.SimpleHecFileImpl;
import hec.rss.model.RssAlt;
import hec.rss.model.RssRun;
import hec.rss.model.RssSystem;
import hec.rss.server.AutoLoadRssRmiWorkspaceImpl;
import hec.rss.server.RssRmiAppImpl;
import java.io.IOException;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.file.Files;
import java.nio.file.Path;
import java.rmi.server.RMISocketFactory;
import mil.army.usace.hec.rmi.csinterface.RmiFileManager;
import mil.army.usace.hec.rmi.server.DSSFileManager;
import mil.army.usace.hec.rmi.server.RemoteWrapper;
import mil.army.usace.hec.rmi.server.RmiFileManagerImpl;

/** Diagnostic for the Bald Eagle example. Operate only on a disposable extracted copy. */
class TryReference {
    static Identifier identify(Path file) {
        String path = file.toAbsolutePath().toString().replace('\\', '/');
        return new Identifier(path, new SimpleHecFileImpl(path));
    }

    public static void main(String[] args) throws Exception {
        Path event = Path.of(args[0]).toAbsolutePath();
        String name = "1993_Nov_Event";
        Path workspaceFile = event.resolve(name + ".wksp");
        if (!Files.readAllLines(workspaceFile).contains("UnitSystemID=1")) {
            throw new IllegalArgumentException("Expected the published unit system");
        }
        RMISocketFactory.setSocketFactory(new RMISocketFactory() {
            public ServerSocket createServerSocket(int port) throws IOException {
                return new ServerSocket(port, 50, InetAddress.getLoopbackAddress());
            }
            public Socket createSocket(String host, int port) throws IOException {
                if (!InetAddress.getByName(host).isLoopbackAddress()) {
                    throw new IOException("This reference uses a local workspace only");
                }
                return new Socket(host, port);
            }
        });
        var files = new RmiFileManagerImpl();
        var dss = new RemoteWrapper(new DSSFileManager());
        var app = new RssRmiAppImpl("HEC-ResSim") {
            public RmiFileManager getFileManager() { return files; }
        };
        var workspaceId = identify(workspaceFile);
        workspaceId.setName(name);
        var workspace = new AutoLoadRssRmiWorkspaceImpl(name, workspaceId) {
            public RmiFileManager getFileManager() { return files; }
            public RemoteWrapper getDSSFileManager() { return dss; }
            public int getUnitSystem() { return 1; }
        };
        workspace.setServer(app);
        workspace.setWorkingDirectory(event.toString().replace('\\', '/'));
        System.out.println("WORKSPACE_READ " + workspace.load());
        var proxies = new ManagerProxyList(workspace);
        proxies.setManagerProxyListContainer(workspace);
        var localWorkspace = new RemoteWrapper(workspace);
        var run = new RssRun();
        var runId = identify(event.resolve("rss/NoDSOps---0.rssrun"));
        System.out.println("RUN_READ " + run.readFile(runId));
        run.setIdentifier(runId);
        run.setForecastDir(event.toString());
        run.setWorkspace(localWorkspace);
        run.setProxyList(proxies);
        var alt = new RssAlt();
        var altId = identify(event.resolve("rss/NoDSOps---0_NoDSOps.ralt"));
        altId.setName("NoDSOps---0_NoDSOps");
        alt.setWorkspace(localWorkspace);
        alt.setProxyList(proxies);
        alt.setIdentifier(altId);
        System.out.println("ALTERNATIVE_READ " + alt.readFile(altId));
        var network = new RssSystem();
        var networkId = identify(event.resolve("rss/networks/NoDSOps---0_Base2003/NoDSOps---0_Base2003.rsys"));
        networkId.setName("NoDSOps---0_Base2003");
        network.setWorkspace(localWorkspace);
        network.setProxyList(proxies);
        network.setIdentifier(networkId);
        System.out.println("NETWORK_READ " + network.readFile(networkId));
        alt.setSystem(network);
        run.setAlternative(alt);
        int status = run.compute();
        System.out.println("COMPUTE_STATUS " + status);
        System.exit(status);
    }
}
