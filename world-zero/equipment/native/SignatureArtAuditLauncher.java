package origins.equipment;

import java.net.URL;
import java.net.URLClassLoader;
import java.nio.file.Path;
import java.util.Arrays;

/** Keep the fixture's default package isolated from signed official game classes. */
public final class SignatureArtAuditLauncher {
    private SignatureArtAuditLauncher() {}
    public static void main(String[] args) throws Exception {
        try (var fixture = new URLClassLoader(new URL[]{Path.of(args[0]).toUri().toURL()},
                                             SignatureArtAuditLauncher.class.getClassLoader())) {
            Class.forName("SignatureArtClientAudit", true, fixture).getMethod("main", String[].class)
                .invoke(null, (Object) Arrays.copyOfRange(args,1,args.length));
        }
    }
}
