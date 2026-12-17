package origins.fishing;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.FileAlreadyExistsException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.nio.file.attribute.PosixFileAttributes;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Arrays;
import java.util.Objects;
import java.util.Set;
import java.nio.file.attribute.PosixFilePermission;
import java.util.UUID;

/** Private offline durable primitive; never called by the live reel, provider, or general admissions. */
final class PrivateReelBurnStore {
    enum Result { DURABLY_BURNED, ALREADY_BURNED, REFUSED }
    private static final LinkOption NOFOLLOW=LinkOption.NOFOLLOW_LINKS;
    private static final String MANIFEST="deployment.v1";
    private static final Set<PosixFilePermission> PRIVATE_DIRECTORY=PosixFilePermissions.fromString("rwx------");
    private static final Set<PosixFilePermission> PRIVATE_FILE=PosixFilePermissions.fromString("rw-------");
    private final Path root;
    private final UUID world;
    private final Object directoryKey;
    private final Object manifestKey;
    private final java.nio.file.attribute.UserPrincipal owner;

    private PrivateReelBurnStore(Path root,UUID world,Object directoryKey,Object manifestKey,
                                 java.nio.file.attribute.UserPrincipal owner) {
        this.root=root; this.world=world; this.directoryKey=directoryKey; this.manifestKey=manifestKey;
        this.owner=owner;
    }

    /**
     * Provision exactly one previously absent path under an operator-controlled local directory.
     * Never use this during adapter startup; an incomplete namespace is a permanent refusal.
     */
    static void provision(Path absent, UUID deployment, boolean localFilesystemAttested) throws IOException {
        require(localFilesystemAttested && valid(deployment),"local durable POSIX deployment required");
        Path root=location(absent);
        Files.createDirectory(root,PosixFilePermissions.asFileAttribute(PRIVATE_DIRECTORY));
        byte[] text=metadata(deployment);
        try(var directory=openDirectory(root); var parent=openDirectory(root.getParent());
            var manifest=FileChannel.open(root.resolve(MANIFEST),
                java.util.Set.of(StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE,NOFOLLOW),
                PosixFilePermissions.asFileAttribute(PRIVATE_FILE))) {
            var bytes=ByteBuffer.wrap(text);
            while(bytes.hasRemaining()) manifest.write(bytes);
            manifest.force(true);
            directory.force(true);
            parent.force(true);
        }
    }

    /** Trusted explicit deployment identity must come from immutable external world configuration. */
    static PrivateReelBurnStore open(Path provisioned,UUID expectedDeployment,boolean localFilesystemAttested)
            throws IOException {
        require(localFilesystemAttested && valid(expectedDeployment),"local durable POSIX deployment required");
        var root=location(provisioned);
        var d=attributes(root);
        require(d.isDirectory() && PRIVATE_DIRECTORY.equals(d.permissions()) && d.fileKey()!=null,
                "unsafe private namespace");
        require(d.owner().equals(attributes(root.getParent()).owner()),"different namespace parent owner");
        var m=checkedManifest(root,expectedDeployment,d.owner());
        // Production support is deliberately not inferred from a filesystem's name. On this
        // private utility, verify directory sync support now as well as the trusted attestation.
        try(var directory=openDirectory(root); var parent=openDirectory(root.getParent())) {
            directory.force(true);
            parent.force(true);
        }
        return new PrivateReelBurnStore(root,expectedDeployment,d.fileKey(),m.fileKey(),d.owner());
    }

    /** Atomic compare-and-burn. Any incomplete or ambiguous outcome is never authorization. */
    Result burn(UUID deployment,UUID floatId) {
        if(!world.equals(deployment) || !valid(floatId)) return Result.REFUSED;
        var target=root.resolve("float-"+floatId);
        try(var directory=openDirectory(root)) {
            verifyNamespace();
            try {
                // Existence, not file contents, is the decision. CREATE_NEW is the only writer,
                // so a partial/prepared empty record still burns the float after a crash.
                try(var marker=FileChannel.open(target,
                    Set.of(StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE,NOFOLLOW),
                    PosixFilePermissions.asFileAttribute(PRIVATE_FILE))) {
                    marker.force(true);
                }
            } catch(FileAlreadyExistsException e) {
                var a=attributes(target);
                if(!safeFile(a,owner) || a.size()!=0) return Result.REFUSED;
                return Result.ALREADY_BURNED;
            }
            // A successful directory sync durably publishes this empty tombstone. An I/O
            // failure emits no success; never attempt removal, repair, or compensation here.
            directory.force(true);
            verifyNamespace();
            var marker=attributes(target);
            require(safeFile(marker,owner) && marker.size()==0,"ambiguous burn record");
            return Result.DURABLY_BURNED;
        } catch(IOException | RuntimeException unavailable) {
            return Result.REFUSED;
        }
    }

    private void verifyNamespace() throws IOException {
        var d=attributes(root);
        require(d.isDirectory() && PRIVATE_DIRECTORY.equals(d.permissions()) && owner.equals(d.owner())
                && directoryKey.equals(d.fileKey()),"namespace replaced or permissions changed");
        var m=checkedManifest(root,world,owner);
        require(manifestKey.equals(m.fileKey()),"deployment manifest replaced");
    }
    private static PosixFileAttributes checkedManifest(Path root,UUID world,java.nio.file.attribute.UserPrincipal owner)
            throws IOException {
        var file=root.resolve(MANIFEST);
        var a=attributes(file);
        byte[] expected=metadata(world);
        require(safeFile(a,owner) && a.size()==expected.length,"incomplete or unsafe deployment manifest");
        try(var fd=FileChannel.open(file,StandardOpenOption.READ,NOFOLLOW)) {
            var content=ByteBuffer.allocate(expected.length+1);
            while(content.hasRemaining() && fd.read(content)>0) {}
            require(content.position()==expected.length
                    && Arrays.equals(expected,Arrays.copyOf(content.array(),expected.length)),"deployment mismatch");
        }
        return a;
    }
    private static boolean safeFile(PosixFileAttributes a,java.nio.file.attribute.UserPrincipal owner) {
        return a.isRegularFile() && PRIVATE_FILE.equals(a.permissions()) && owner.equals(a.owner()) && a.fileKey()!=null;
    }
    private static Path location(Path path) throws IOException {
        Objects.requireNonNull(path);
        var full=path.toAbsolutePath().normalize();
        var parent=full.getParent();
        require(parent!=null && parent.toRealPath().equals(parent),"symlinked or absent namespace parent");
        var p=attributes(parent);
        require(p.isDirectory() && PRIVATE_DIRECTORY.equals(p.permissions()),"namespace parent must be a private directory");
        return full;
    }
    private static PosixFileAttributes attributes(Path path) throws IOException {
        return Files.readAttributes(path,PosixFileAttributes.class,NOFOLLOW);
    }
    private static FileChannel openDirectory(Path d) throws IOException {
        return FileChannel.open(d,StandardOpenOption.READ,NOFOLLOW);
    }
    private static byte[] metadata(UUID deployment) {
        return ("origins:private-reel-burn-v1\n"+deployment+"\n").getBytes(StandardCharsets.US_ASCII);
    }
    private static boolean valid(UUID id) {
        return id!=null && (id.getMostSignificantBits()!=0 || id.getLeastSignificantBits()!=0);
    }
    private static void require(boolean valid,String argument) throws IOException {
        if(!valid) throw new IOException(argument);
    }
}
