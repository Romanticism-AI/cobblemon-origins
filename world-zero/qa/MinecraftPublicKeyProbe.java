// Pure client smoke; never loads Minecraft, binds a port, or authenticates.
import java.io.IOException;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.security.cert.CertPathBuilderException;
import java.security.cert.CertPathValidatorException;
import java.security.cert.CertificateException;
import javax.net.ssl.HttpsURLConnection;
import javax.net.ssl.SSLException;
import javax.net.ssl.SSLHandshakeException;

class MinecraftPublicKeyProbe {
    static final URI PUBLIC_KEYS=URI.create("https://api.minecraftservices.com/publickeys");
    static final URI SESSION_FRONT_DOOR=URI.create("https://sessionserver.mojang.com/");
    static final String SYSTEM_TRUST="/etc/ssl/certs/java/cacerts";
    static final int MAX=65536;
    static boolean resolves(String site) {
        try { return InetAddress.getAllByName(site).length>0; }
        catch (UnknownHostException failure) { return false; }
    }
    public static void main(String[] args) throws IOException {
        boolean systemTrust=args.length==1 && args[0].equals("--installed-system-trust");
        boolean dedicated=args.length==1 && args[0].equals("--dedicated-direct");
        final String configuredTrust=System.getProperty("javax.net.ssl.trustStore");
        if ((!systemTrust && ((!dedicated && args.length!=0) || configuredTrust!=null))
                || (systemTrust && !SYSTEM_TRUST.equals(configuredTrust)))
            throw new IllegalArgumentException("No credentials, arbitrary endpoints or custom trust stores");
        System.out.println("usesInstalledSystemTrust="+systemTrust);
        System.out.println("dedicatedDirectPolicy="+dedicated);
        final List<Proxy> configured=ProxySelector.getDefault().select(PUBLIC_KEYS);
        if (!dedicated && configured.stream().anyMatch(p->p.type()==Proxy.Type.SOCKS))
            throw new IllegalArgumentException("Use the same approved direct/HTTPS policy as the server");
        boolean direct= resolves(PUBLIC_KEYS.getHost());
        boolean sessions= resolves("sessionserver.mojang.com");
        System.out.println("minecraftServicesDirectDns="+direct);
        System.out.println("sessionServiceDirectDns="+sessions);
        System.out.println("httpsProxyConfigured="+configured.stream().anyMatch(p->p.type()==Proxy.Type.HTTP));
        if (dedicated && (!direct || !sessions)) {
            System.out.println("failureCategory=name_resolution");
            System.exit(2);
        }
        HttpsURLConnection c=connection(PUBLIC_KEYS,dedicated);
        c.setInstanceFollowRedirects(false);
        c.setConnectTimeout(6000);
        c.setReadTimeout(6000);
        try {
            int code=c.getResponseCode();
            String mime=c.getContentType();
            System.out.println("publicKeysHttpStatus="+code);
            if(code!=200||mime==null||!mime.startsWith("application/json")) {
                System.out.println("failureCategory=http_or_content");
                System.exit(4);
            }
            byte[] bytes;
            try(var in=c.getInputStream()) { bytes=in.readNBytes(MAX+1); }
            String body=new String(bytes,StandardCharsets.UTF_8);
            if(bytes.length>MAX||!body.contains("\"profilePropertyKeys\"")||!body.contains("\"playerCertificateKeys\"")
                    ||!body.contains("\"publicKey\"")) {
                System.out.println("failureCategory=unexpected_response_shape");
                System.exit(4);
            }
            System.out.println("verifiedTlsPublicMetadata=true");
            System.out.println("authenticatedLoginAttempted=false");
            if (systemTrust || dedicated) sessionFrontDoor(dedicated);
        } catch(UnknownHostException e) {
            System.out.println("failureCategory=name_resolution");System.exit(2);
        } catch(SSLHandshakeException e) {
            boolean certificate=false;
            for (Throwable t=e;t!=null;t=t.getCause()) {
                if(t instanceof CertPathBuilderException||t instanceof CertPathValidatorException||t instanceof CertificateException) {
                    certificate=true;
                    break;
                }
            }
            System.out.println("failureCategory="+(certificate?"tls_certificate_validation":"tls_handshake"));
            System.exit(3);
        } catch(SSLException e) {
            System.out.println("failureCategory=tls_transport");System.exit(3);
        } catch(SocketTimeoutException e) {
            System.out.println("failureCategory=transport_timeout");System.exit(5);
        } catch(ConnectException e) {
            System.out.println("failureCategory=transport_connection");System.exit(5);
        } finally {
            c.disconnect();
        }
    }
    private static HttpsURLConnection connection(URI uri,boolean dedicated) throws IOException {
        return (HttpsURLConnection)(dedicated ? uri.toURL().openConnection(Proxy.NO_PROXY) :
                uri.toURL().openConnection());
    }
    private static void sessionFrontDoor(boolean dedicated) throws IOException {
        HttpsURLConnection c=connection(SESSION_FRONT_DOOR,dedicated);
        c.setRequestMethod("HEAD");
        c.setInstanceFollowRedirects(false);
        c.setConnectTimeout(6000);
        c.setReadTimeout(6000);
        try {
            int code=c.getResponseCode();
            System.out.println("sessionFrontDoorHttpStatus="+code);
            final boolean certificate=c.getServerCertificates().length>0;
            final boolean blocked=c.getHeaderField("X-Mitmproxy-Blocked-Reason")!=null;
            System.out.println("sessionFrontDoorCertificateVerified="+certificate);
            System.out.println("sessionFrontDoorExplicitProxyDenial="+blocked);
            System.out.println("sessionEndpointOrLoginAttempted=false");
            if (dedicated && (code<200 || code>=500 || !certificate || blocked)) System.exit(4);
        } finally {
            c.disconnect();
        }
    }
}
