package origins.partybond.root;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.FileAlreadyExistsException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.nio.file.attribute.PosixFileAttributes;
import java.nio.file.attribute.PosixFilePermission;
import java.nio.file.attribute.PosixFilePermissions;
import java.nio.file.attribute.UserPrincipal;
import java.util.Arrays;
import java.util.Set;
import java.util.UUID;

/** Local append-only, explicitly provisioned audit storage. Never read on the Minecraft thread. */
final class HunterGrantAuditStore {
    enum Status { NO_RECORD, PROPOSED_BLOCKED, RETIRED, REFUSED }
    enum Change { DURABLE, ALREADY_PRESENT, REFUSED }
    private static final LinkOption NOFOLLOW=LinkOption.NOFOLLOW_LINKS;
    private static final String META="deployment.v1";
    private static final Set<PosixFilePermission> D=PosixFilePermissions.fromString("rwx------");
    private static final Set<PosixFilePermission> F=PosixFilePermissions.fromString("rw-------");
    private record Identity(Object key,UserPrincipal owner){}
    private final Path root;
    private final UUID deployment;
    private final Identity parent,dir,manifest;
    private HunterGrantAuditStore(Path p,UUID d,Identity par,Identity self,Identity meta){
        root=p;deployment=d;parent=par;dir=self;manifest=meta;
    }

    static void provision(Path absent,UUID deployment,boolean localPosixAttested)throws IOException{
        if(!localPosixAttested||!HunterSessionScope.valid(deployment))throw new IOException("no private POSIX deployment");
        var root=location(absent);
        var parent=directoryIdentity(root.getParent());
        Files.createDirectory(root,PosixFilePermissions.asFileAttribute(D));
        var self=directoryIdentity(root);
        require(parent.owner.equals(self.owner),"different namespace owner");
        create(root.resolve(META),metadata(deployment));
        sync(root);
        sync(root.getParent());
    }
    static HunterGrantAuditStore open(Path path,UUID deployment,boolean localPosixAttested)throws IOException{
        if(!localPosixAttested||!HunterSessionScope.valid(deployment))throw new IOException("no private POSIX deployment");
        var root=location(path);
        var parent=directoryIdentity(root.getParent());
        var self=directoryIdentity(root);
        require(parent.owner.equals(self.owner),"different namespace owner");
        var meta=read(root.resolve(META),self.owner,metadata(deployment).length);
        require(Arrays.equals(meta.bytes,metadata(deployment)),"wrong deployment namespace");
        sync(root);
        sync(root.getParent());
        return new HunterGrantAuditStore(root,deployment,parent,self,meta.identity);
    }

    Change record(HunterGrantAudit.Proposal q){return change(q,false);}
    Change retire(HunterGrantAudit.Proposal q){return change(q,true);}
    private Change change(HunterGrantAudit.Proposal q,boolean retirement){
        if(q==null||!q.valid()||!deployment.equals(q.deployment()))return Change.REFUSED;
        try {
            verify();
            var req=q.request();
            var expected=q.canonical();
            if(retirement&&!Arrays.equals(row(file(req,false)).bytes,expected))return Change.REFUSED;
            if(!retirement&&exists(file(req,true)))return Change.REFUSED;
            var target=file(req,retirement);
            boolean fresh=true;
            try{create(target,expected);}
            catch(FileAlreadyExistsException incumbent){fresh=false;}
            // A previous interrupted writer may have left a complete but unsynced exact
            // row. Retry never repairs bytes; it certifies them again before returning.
            var observed=row(target);
            if(!Arrays.equals(observed.bytes,expected))return Change.REFUSED;
            if(!fresh){
                try(var f=FileChannel.open(target,StandardOpenOption.WRITE,NOFOLLOW)){f.force(true);}
            }
            sync(root);
            verify();
            var finalRow=row(target);
            if(!observed.identity.equals(finalRow.identity)||!Arrays.equals(finalRow.bytes,expected))return Change.REFUSED;
            if(!retirement&&exists(file(req,true)))return Change.REFUSED;
            return fresh?Change.DURABLE:Change.ALREADY_PRESENT;
        }catch(IOException|RuntimeException unavailable){return Change.REFUSED;}
    }
    Status inspect(HunterGrantAudit.Proposal expected){
        if(expected==null||!expected.valid()||!deployment.equals(expected.deployment()))return Status.REFUSED;
        try{
            verify();
            var request=expected.request();
            var p=file(request,false);var r=file(request,true);
            boolean retired=exists(r);
            if(!exists(p))return retired?Status.REFUSED:Status.NO_RECORD;
            if(!Arrays.equals(row(p).bytes,expected.canonical()))return Status.REFUSED;
            if(retired||exists(r)){
                if(!Arrays.equals(row(r).bytes,expected.canonical()))return Status.REFUSED;
                verify();
                return Status.RETIRED;
            }
            verify();
            return Status.PROPOSED_BLOCKED;
        }catch(IOException|RuntimeException unavailable){return Status.REFUSED;}
    }

    private record Read(Identity identity,byte[] bytes){}
    private Read row(Path path)throws IOException {
        var r=read(path,dir.owner,HunterGrantAudit.ROW_BYTES);
        require(HunterGrantAudit.parse(r.bytes)!=null,"invalid or incomplete Hunter audit record");
        return r;
    }
    private Path file(UUID request,boolean retired){return root.resolve((retired?"retired-":"proposed-")+request);}
    private static byte[] metadata(UUID u){return ("origins:closed-hunter-grant-audit-v1\n"+u+"\n").getBytes(StandardCharsets.US_ASCII);}
    private void verify()throws IOException{
        require(parent.equals(directoryIdentity(root.getParent()))&&dir.equals(directoryIdentity(root)),"namespace replaced");
        var data=read(root.resolve(META),dir.owner,metadata(deployment).length);
        require(manifest.equals(data.identity)&&Arrays.equals(data.bytes,metadata(deployment)),"deployment metadata replaced");
    }
    private static Path location(Path p)throws IOException {
        require(p!=null,"absent path");
        var path=p.toAbsolutePath().normalize();var parent=path.getParent();
        require(parent!=null&&parent.toRealPath().equals(parent),"symlinked namespace parent");
        return path;
    }
    private static Identity directoryIdentity(Path p)throws IOException{
        // Identical real paths on every read reject parent-path replacement by a symlink.
        require(p.toRealPath().equals(p),"symlinked namespace");
        var a=attributes(p);
        require(a.isDirectory()&&D.equals(a.permissions())&&a.fileKey()!=null,"unsafe private directory");
        return new Identity(a.fileKey(),a.owner());
    }
    private static PosixFileAttributes attributes(Path p)throws IOException {
        return Files.readAttributes(p,PosixFileAttributes.class,NOFOLLOW);
    }
    private static boolean exists(Path p)throws IOException{
        try{attributes(p);return true;}catch(NoSuchFileException absent){return false;}
    }
    private static Identity fileIdentity(Path p,UserPrincipal owner,int size)throws IOException{
        var a=attributes(p);
        require(a.isRegularFile()&&F.equals(a.permissions())&&owner.equals(a.owner())&&a.fileKey()!=null&&a.size()==size,
            "unsafe or incomplete private file");
        return new Identity(a.fileKey(),a.owner());
    }
    private static Read read(Path p,UserPrincipal owner,int size)throws IOException{
        var before=fileIdentity(p,owner,size);
        var b=ByteBuffer.allocate(size+1);
        try(var f=FileChannel.open(p,StandardOpenOption.READ,NOFOLLOW)){
            while(b.hasRemaining()&&f.read(b)>0){}
            require(b.position()==size,"incomplete audit file");
        }
        require(before.equals(fileIdentity(p,owner,size)),"audit file replaced");
        return new Read(before,Arrays.copyOf(b.array(),size));
    }
    private static void create(Path p,byte[] expected)throws IOException{
        try(var f=FileChannel.open(p,Set.of(StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE,NOFOLLOW),
            PosixFilePermissions.asFileAttribute(F))) {
            var b=ByteBuffer.wrap(expected);
            while(b.hasRemaining())f.write(b);
            f.force(true);
        }
    }
    private static void sync(Path directory)throws IOException{
        try(var f=FileChannel.open(directory,StandardOpenOption.READ,NOFOLLOW)){f.force(true);}
    }
    private static void require(boolean valid,String why)throws IOException{if(!valid)throw new IOException(why);}
}
