package origins.population.signed;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFileAttributes;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Set;
import java.util.UUID;
import java.util.zip.CRC32C;
import static java.nio.file.StandardOpenOption.*;

/** Single permanent attempt in a distinct namespace; no recovery, rewrite or Gustbreak V1 reader. */
final class SignedPopulationJournal implements AutoCloseable {
    static final LinkOption NOFOLLOW=LinkOption.NOFOLLOW_LINKS;
    private static final long MAX_BYTES=2048;
    enum Phase { EMPTY, PENDING, BOUND }
    record Key(UUID deployment,UUID retainedWorld,SignedPopulationSite site,boolean laterMap,boolean finalMap,boolean currentMap,boolean commercialMap) {
        Key(UUID deployment,UUID retainedWorld,SignedPopulationSite site){this(deployment,retainedWorld,site,false,false,false,false);}
        Key(UUID deployment,UUID retainedWorld,SignedPopulationSite site,boolean laterMap){this(deployment,retainedWorld,site,laterMap,false,false,false);}
        Key(UUID deployment,UUID retainedWorld,SignedPopulationSite site,boolean laterMap,boolean finalMap){this(deployment,retainedWorld,site,laterMap,finalMap,false,false);}
        Key(UUID deployment,UUID retainedWorld,SignedPopulationSite site,boolean laterMap,boolean finalMap,boolean currentMap){this(deployment,retainedWorld,site,laterMap,finalMap,currentMap,false);}
        boolean valid(){return real(deployment)&&real(retainedWorld)&&!deployment.equals(retainedWorld)&&site!=null
            &&(!(site.newCommercialProposal()||site.hoverProposal())||commercialMap)&&!(commercialMap&&(laterMap||finalMap||currentMap))&&(!commercialMap||SignedPopulationCommercialMap.localPin(site)!=null)
            &&!(laterMap&&finalMap)&&!(currentMap&&(laterMap||finalMap))&&(!laterMap||SignedPopulationLateMap.localPin(site)!=null)
            &&(!finalMap||SignedPopulationFinalMap.localPin(site)!=null)&&(!currentMap||SignedPopulationCurrentMap.localPin(site)!=null);}
        String header(){
            if(commercialMap)return "ORIGINS-SIGNED-POP-V5 "+deployment+" "+retainedWorld+" "+site.headerPin()+" "+SignedPopulationCommercialMap.ARCHIVE+" "+SignedPopulationCommercialMap.localPin(site);
            if(currentMap)return "ORIGINS-SIGNED-POP-V4 "+deployment+" "+retainedWorld+" "+site.headerPin()+" "+SignedPopulationCurrentMap.ARCHIVE+" "+SignedPopulationCurrentMap.localPin(site);
            if(finalMap)return "ORIGINS-SIGNED-POP-V3 "+deployment+" "+retainedWorld+" "+site.headerPin()+" "
                +SignedPopulationFinalMap.ARCHIVE+" "+SignedPopulationFinalMap.localPin(site);
            return laterMap?"ORIGINS-SIGNED-POP-V2 "+deployment+" "+retainedWorld+" "+site.headerPin()+" "
                +SignedPopulationLateMap.ARCHIVE+" "+SignedPopulationLateMap.localPin(site)
                :"ORIGINS-SIGNED-POP-V1 "+deployment+" "+retainedWorld+" "+site.headerPin();
        }
        @Override public String toString(){return "[private signed population namespace]";}
    }
    record Original(long savedTick,UUID entity,UUID pokemon) {
        boolean valid(){return savedTick>=0&&savedTick<=Long.MAX_VALUE-64&&real(entity)&&real(pokemon);}
        @Override public String toString(){return "[private signed population original]";}
    }
    private final FileChannel file;
    private final FileLock lock;
    private final Path retained;
    private final Object identity,parentIdentity;
    private final Thread owner=Thread.currentThread();
    private Phase phase=Phase.EMPTY;
    private Original original;
    private boolean failed;

    private SignedPopulationJournal(FileChannel f,FileLock l,Path p,Object i,Object parent){
        file=f;lock=l;retained=p;identity=i;parentIdentity=parent;
    }
    /** No implicit startup creation. Separate local owner-only namespace; never takes a game object. */
    static void provision(Path absent,Key key,boolean durableLocalAttested)throws IOException {
        require(durableLocalAttested&&key!=null&&key.valid(),"approved local signed population namespace required");
        var path=location(absent);
        try(var f=FileChannel.open(path,Set.of(CREATE_NEW,WRITE,NOFOLLOW),
                         PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
            var d=FileChannel.open(path.getParent(),READ,NOFOLLOW)){
            write(f,key.header());
            d.force(true);
        }
    }
    static SignedPopulationJournal open(Path retained,Key key,boolean durableLocalAttested)throws IOException {
        require(durableLocalAttested&&key!=null&&key.valid(),"approved local signed population namespace required");
        var p=location(retained);
        var info=attrs(p);
        require(info.isRegularFile()&&info.permissions().equals(PosixFilePermissions.fromString("rw-------"))
            &&info.owner().equals(attrs(p.getParent()).owner())&&info.fileKey()!=null,"unsafe signed population journal");
        var f=FileChannel.open(p,READ,WRITE,NOFOLLOW);
        try{
            var lock=f.tryLock();
            require(lock!=null,"population journal is already claimed");
            require(info.fileKey().equals(attrs(p).fileKey()),"journal identity changed");
            require(f.size()>=1&&f.size()<=MAX_BYTES,"signed journal size");
            var data=ByteBuffer.allocate(Math.toIntExact(f.size()));
            while(data.hasRemaining())require(f.read(data)>0,"incomplete signed journal");
            String[] lines=new String(data.array(),StandardCharsets.US_ASCII).split("\n",-1);
            require(lines.length>=2&&lines.length<=4&&lines[lines.length-1].isEmpty()
                &&key.header().equals(unseal(lines[0])),"foreign or torn signed journal");
            var j=new SignedPopulationJournal(f,lock,p,info.fileKey(),attrs(p.getParent()).fileKey());
            for(int i=1;i<lines.length-1;i++){
                var fields=unseal(lines[i]).split(" ",-1);
                require(fields.length==4&&fields[0].equals(i==1?"P":"B"),"unexpected journal operation");
                var next=new Original(Long.parseLong(fields[1]),UUID.fromString(fields[2]),UUID.fromString(fields[3]));
                require(next.valid()&&body(fields[0],next).equals(String.join(" ",fields)),"noncanonical original");
                if(i==2)require(next.equals(j.original),"different bound original");
                j.original=next;j.phase=i==1?Phase.PENDING:Phase.BOUND;
            }
            return j;
        }catch(IOException|RuntimeException denied){try{f.close();}catch(IOException close){denied.addSuppressed(close);}
            throw new IOException("signed population journal unavailable",denied);}
    }
    void validateRetained()throws IOException{require(available(),"closed signed journal");stable();}
    boolean available(){return owner==Thread.currentThread()&&!failed&&file.isOpen()&&lock.isValid();}
    Phase phase(){return available()?phase:null;}
    Original original(){return available()?original:null;}
    boolean reserve(Original r){
        if(!available()||phase!=Phase.EMPTY||r==null||!r.valid())return false;
        return publish("P",Phase.PENDING,r);
    }
    boolean bind(Original r){
        if(!available()||phase!=Phase.PENDING||!original.equals(r))return false;
        return publish("B",Phase.BOUND,r);
    }
    private boolean publish(String op,Phase next,Original row){
        try{
            stable();file.position(file.size());write(file,body(op,row));stable();
            phase=next;original=row;return true;
        }catch(IOException|RuntimeException uncertain){failed=true;return false;}
    }
    private void stable()throws IOException{
        require(location(retained).equals(retained),"signed journal location changed");
        var a=attrs(retained);
        var p=attrs(retained.getParent());
        require(parentIdentity!=null&&parentIdentity.equals(p.fileKey())&&identity.equals(a.fileKey())
            &&a.isRegularFile()&&a.owner().equals(p.owner())&&a.permissions().equals(PosixFilePermissions.fromString("rw-------")),
            "signed population journal path replaced");
    }
    private static String body(String op,Original r){return op+" "+r.savedTick+" "+r.entity+" "+r.pokemon;}
    private static String checksum(String body){
        var crc=new CRC32C();crc.update(body.getBytes(StandardCharsets.US_ASCII));return Long.toHexString(crc.getValue());
    }
    static String unseal(String line)throws IOException{
        int index=line.lastIndexOf(' ');
        require(index>0,"missing checksum");
        var body=line.substring(0,index);
        require(checksum(body).equals(line.substring(index+1)),"signed population checksum mismatch");
        return body;
    }
    static byte[] sealedRow(String body){return (body+" "+checksum(body)+"\n").getBytes(StandardCharsets.US_ASCII);}
    static void write(FileChannel f,String body)throws IOException{
        var b=ByteBuffer.wrap(sealedRow(body));
        require(f.position()+b.remaining()<=MAX_BYTES,"signed population size limit");
        while(b.hasRemaining())require(f.write(b)>0,"population write stopped");
        f.force(true);
    }
    static PosixFileAttributes attrs(Path p)throws IOException{return Files.readAttributes(p,PosixFileAttributes.class,NOFOLLOW);}
    static Path location(Path p)throws IOException{
        require(p!=null,"missing journal");
        var full=p.toAbsolutePath().normalize();var parent=full.getParent();
        require(parent!=null&&parent.toRealPath().equals(parent)&&attrs(parent).isDirectory()
            &&attrs(parent).permissions().equals(PosixFilePermissions.fromString("rwx------")),"unsafe journal parent");
        return full;
    }
    static boolean real(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    static void require(boolean ok,String why)throws IOException{if(!ok)throw new IOException(why);}
    @Override public void close()throws IOException{file.close();}
}
