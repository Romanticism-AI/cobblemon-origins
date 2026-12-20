package origins.population.signed;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.EnumMap;
import java.util.Map;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import static java.nio.file.StandardOpenOption.*;
import static origins.population.signed.SignedPopulationJournal.*;

/** Deployment/world-wide one-shot identity claims, deliberately independent of native loading and site V1 P/B. */
final class SignedPopulationIdentityFence implements AutoCloseable {
    private static final String NAME="origins-signed-identity-fence.v1";
    record Scope(UUID deployment,UUID retainedWorld,Path canonicalFile){
        @Override public String toString(){return "[private signed identity fence scope]";}
    }
    static Scope scope(Path site,Key key){
        return new Scope(key.deployment(),key.retainedWorld(),site.toAbsolutePath().normalize().resolveSibling(NAME));
    }
    private static String header(Scope s){return "ORIGINS-SIGNED-NATIVE-IDS-V1 "+s.deployment()+" "+s.retainedWorld();}
    private static final int BOUND_BYTES=2048;
    private final FileChannel file;
    private final FileLock lock;
    private final Scope scope;
    private final Object identity,parentIdentity;
    private final Thread owner=Thread.currentThread();
    private final Set<UUID> seen=new HashSet<>();
    private record Pair(UUID entity,UUID pokemon){}
    private final Map<SignedPopulationSite,Pair> spent=new EnumMap<>(SignedPopulationSite.class);
    private boolean failed;

    private SignedPopulationIdentityFence(FileChannel f,FileLock l,Scope s,Object id,Object parent){
        file=f;lock=l;scope=s;identity=id;parentIdentity=parent;
    }
    /** Explicit fresh private deployment/world only; never provisions or adopts on attach. */
    static void provision(Path siteSibling,Key key,boolean freshRetainedWorldAttested)throws IOException{
        require(key!=null&&key.valid()&&freshRetainedWorldAttested,"fresh independently approved signed identity scope required");
        var s=scope(location(siteSibling),key);
        try(var entries=Files.list(s.canonicalFile().getParent())){
            require(entries.findAny().isEmpty(),"identity fence requires a fresh empty owner-only directory");
        }
        try(var f=FileChannel.open(s.canonicalFile(),Set.of(CREATE_NEW,WRITE,NOFOLLOW),
                 PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
            var parent=FileChannel.open(s.canonicalFile().getParent(),READ,NOFOLLOW)){
            write(f,header(s));parent.force(true);
        }
    }
    static SignedPopulationIdentityFence open(Scope scope)throws IOException{
        var p=location(scope.canonicalFile());
        var info=attrs(p);
        var parent=attrs(p.getParent());
        require(info.isRegularFile()&&info.permissions().equals(PosixFilePermissions.fromString("rw-------"))
            &&info.owner().equals(parent.owner())&&info.fileKey()!=null&&parent.fileKey()!=null,"unsafe identity fence file");
        var f=FileChannel.open(p,READ,WRITE,NOFOLLOW);
        try{
            var lock=f.tryLock();
            require(lock!=null,"identity fence locked");
            var out=new SignedPopulationIdentityFence(f,lock,scope,info.fileKey(),parent.fileKey());
            out.stable();
            require(f.size()>=1&&f.size()<=BOUND_BYTES,"identity fence size");
            var bytes=ByteBuffer.allocate(Math.toIntExact(f.size()));
            while(bytes.hasRemaining())require(f.read(bytes)>0,"identity fence incomplete");
            var lines=new String(bytes.array(),StandardCharsets.US_ASCII).split("\n",-1);
            require(lines.length>=2&&lines.length<=SignedPopulationSite.values().length+2
                &&lines[lines.length-1].isEmpty()&&header(scope).equals(unseal(lines[0])),"foreign or torn identity fence");
            for(int i=1;i<lines.length-1;i++){
                var fields=unseal(lines[i]).split(" ",-1);
                require(fields.length==3,"invalid identity fence row");
                var site=SignedPopulationSite.valueOf(fields[0]);
                var entity=UUID.fromString(fields[1]);var pokemon=UUID.fromString(fields[2]);
                require(String.join(" ",fields).equals(body(site,entity,pokemon))&&out.fresh(site,entity,pokemon),
                    "duplicated or malformed identity fence row");
                out.record(site,entity,pokemon);
            }
            out.stable();
            return out;
        }catch(IOException|RuntimeException suspect){
            try{f.close();}catch(IOException close){suspect.addSuppressed(close);}
            throw new IOException("signed identity fence unavailable",suspect);
        }
    }
    boolean matches(SignedPopulationSite site,Original row){
        return row!=null&&new Pair(row.entity(),row.pokemon()).equals(spent.get(site));
    }
    Set<UUID> identities(){return Set.copyOf(seen);}
    boolean denies(SignedPopulationSite site){return spent.containsKey(site);}
    boolean burn(SignedPopulationSite site,Original o){
        if(failed||o==null||!o.valid()||!fresh(site,o.entity(),o.pokemon()))return false;
        try{
            stable();file.position(file.size());write(file,body(site,o.entity(),o.pokemon()));stable();
            record(site,o.entity(),o.pokemon());return true;
        }catch(IOException|RuntimeException uncertain){failed=true;return false;}
    }
    void stable()throws IOException{
        require(owner==Thread.currentThread()&&!failed&&file.isOpen()&&lock.isValid(),"identity fence closed");
        var p=location(scope.canonicalFile());
        var a=attrs(p);var parent=attrs(p.getParent());
        require(identity.equals(a.fileKey())&&parentIdentity.equals(parent.fileKey())&&a.isRegularFile()
            &&a.owner().equals(parent.owner())&&a.permissions().equals(PosixFilePermissions.fromString("rw-------")),
            "identity fence file replaced");
    }
    private boolean fresh(SignedPopulationSite site,UUID entity,UUID pokemon){
        return site!=null&&!spent.containsKey(site)&&real(entity)&&real(pokemon)&&!seen.contains(entity)&&!seen.contains(pokemon);
    }
    private void record(SignedPopulationSite site,UUID entity,UUID pokemon){
        spent.put(site,new Pair(entity,pokemon));seen.add(entity);seen.add(pokemon);
    }
    private static String body(SignedPopulationSite site,UUID entity,UUID pokemon){return site.name()+" "+entity+" "+pokemon;}
    @Override public void close()throws IOException{file.close();}
}
