package origins.qa.lifecycle;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.class_5218;
import net.minecraft.server.MinecraftServer;

/** Read-only evidence from exact pack files and real native enabled profile order.
 * No permission, load/enable call, signing key, registration or server launch. */
final class LateNativePackInventory {
    static final Map<String,String> FILES=Map.ofEntries(
        Map.entry("ORIGINS-Blackglass-Survey-Chalk-OFF.zip","83950a1c3a1252be25cf944e5761943f49cce8151da0579a8ce7425c4229f069"),
        Map.entry("ORIGINS-Canonical-Arrival-OFF.zip","4510bf2a5d101543931c0b05f16ae4d53d44eac7c14db9771cf0401657de8c09"),
        Map.entry("ORIGINS-Canonical-Blackglass-Copper-OFF.zip","c256b86fd82ea31ab627828e24502f9e6e56bc79dda6595536ea5ff332a76de4"),
        Map.entry("ORIGINS-Canonical-Class-OFF.zip","561fc42ba3823d90b1029bff2954bd6a7d405e3344a1289e159bbccd8e5e6f14"),
        Map.entry("ORIGINS-Canonical-Discovery-OFF.zip","8df946d6661eb2c6c8c7a36e37a530488cc6bfbc80cc1cdb34d85589fac24404"),
        Map.entry("ORIGINS-Canonical-Drills-OFF.zip","4f5d7bf86260366d0a5cf799e5478bbba193fb65c46c68a13fc3c782d417674d"),
        Map.entry("ORIGINS-Canonical-Expedition-XP-OFF.zip","cacb8b8685f56f5ededf7d76360d2c260f256aa5163c65eb1366344fff395f0b"),
        Map.entry("ORIGINS-Canonical-Frostpine-OFF.zip","9922e003d5a847130ab04adfdee10a37fb37e7b8f3b733f7ec709bc24a0efd76"),
        Map.entry("ORIGINS-Canonical-Repair-Kit-OFF.zip","f4b00920093cefc3209b8f9cdb5760d4f7199b3b368df13f695a1e6b206600b8"),
        Map.entry("ORIGINS-Canonical-Rift-Ring-OFF.zip","7c2e0c999ac147bf39033d5a4bbaab4db4a0e8c45793fc3a29b8bdc871ad440b"),
        Map.entry("ORIGINS-Canonical-Room-Authority-OFF.zip","6cf40329b99f921d0281f193812ab430c2332bddd990df5f898c8757a0c450ac"),
        Map.entry("ORIGINS-Canonical-Solo-Admission-OFF.zip","a43b08a441916f0a86a597d89ecad9d35167a73d8f1c15f01aac009aa15c4079"),
        Map.entry("ORIGINS-Canonical-Starter-Service-OFF.zip","2ad20a63f9260dd0392a03e91e9aae5b30f42a73c4d7f4bc279c6dfd540c1b0d"),
        Map.entry("ORIGINS-Canonical-Stormfern-OFF.zip","618fa4f0ad6f0752477deb6c3ce3f633c2123f6a1e69467d781c9779a312d454"),
        Map.entry("ORIGINS-Canonical-Talents-OFF.zip","df9e422c5ecd9ed0f5299d80e68bd53645f6d3d42a71e17d6c6cb7f9fc85f52f"),
        Map.entry("ORIGINS-Canonical-Tools-OFF.zip","795be15eb27267a04643477bc9e2ec7cc8a58947a6b1ab7de711dad9311d25d3"),
        Map.entry("ORIGINS-Canonical-Workshops-OFF.zip","b9c1df9182f192d02b43df32c75c3016b14e4ece3faea0adceb45bd0da442630"),
        Map.entry("ORIGINS-Ember-Scrape-Sootcap-Cook-OFF.zip","3d0ccf723ef4b0d0f450910ee369727bd4cbb214d535628154743491c8a01886"),
        Map.entry("ORIGINS-Field-Signs-OFF.zip","96f9e2c407d6f2f16304f0325079f60a2a12f98e568cc5836694b35e5be87c6f"),
        Map.entry("ORIGINS-Iceglass-Commercial-OFF.zip","889cf7b41ff257d345987e5b48a8d8da131efeb90becf7ded21e005b0964a968"),
        Map.entry("ORIGINS-Iceglass-Observation-Private.zip","b07f62da3cf09fbaa5982db24a681472a9e6f89df0e8dad6250d2a80dfcb7072"),
        Map.entry("ORIGINS-Iceglass-Qualification-OFF.zip","90dc9e5bc8470a6878ead43d05e8a08739629d8edb2190bf2ddc1d647d1d4605"),
        Map.entry("ORIGINS-Lockbank-Clay-Shared-OFF.zip","8ee0e71a4b02f4715d6872c22844693bea410a211b91a5e3e2da0c46c079603f"),
        Map.entry("ORIGINS-Meltwater-Lantern-Salve-Q2-OFF.zip","93fe1dea1abc0521e11fa0bf9dae1f680be112bfd6f6fa301a551b8d3b0e298c"),
        Map.entry("ORIGINS-Private-Priest-Aid-Talent-OFF.zip","1cff9d9429a4c2bdc22cbc14c0d329ade17676d88410a5cff2f0138b05df08a8"),
        Map.entry("ORIGINS-Private-Priest-Cleanse-OFF.zip","ea6f7140b2cf468d305639a5a1b14f707327e6b75a05472b017e2c16d794f556"),
        Map.entry("ORIGINS-Private-Rogue-Sidestep-Talent-OFF.zip","a7d9e634882b9a5e655f52fa568d1374c95bcff81d0a0b54c97f4e4178df5d2a"),
        Map.entry("ORIGINS-Regional-Cook-Expansion-OFF.zip","2e7bd29f55476ffb1be2e0dedb28e849033a505c1ba3107321ba51b4269447c1"),
        Map.entry("ORIGINS-Rushwater-Field-Poultice-OFF.zip","53fe5a6bdd2e7b255b6d1a94eba6df3e62c5b5103109a6f2b1fd95be556de583"),
        Map.entry("ORIGINS-Rushwater-Siltbud-Cook-LINKED-OFF.zip","0e5049291985ea536d7cba8b67f4085de88ec6fe50386f05b96764e1e425917c"),
        Map.entry("Shore-Field-Cook-Scoped-XP-OFF.zip","f5a9c5857db1089647a04881b5f137f1cd2e02ad3a4a885aa04692427b7404da")
    );
    static final List<String> FILE_IDS=FILES.keySet().stream().sorted().map(n->"file/"+n).toList();
    static final String WORKSHOP_INPUT="c6cba140e9bb7e4cbb237df9727f05f2d16eb287dd1ae06b04be3f142267c1a6";
    static final Map<String,String> WORKSHOP_FILES;
    static final List<String> WORKSHOP_IDS;
    static{
        var m=new java.util.TreeMap<String,String>(FILES);
        m.put("ORIGINS-Native-Workshop-Input-OFF.zip",WORKSHOP_INPUT);
        WORKSHOP_FILES=Map.copyOf(m);WORKSHOP_IDS=m.keySet().stream().map(n->"file/"+n).toList();
    }

    record Identity(Object key,long size,long modified){}
    static final class FileWitness {
        private final Path directory;private final Object directoryKey;private final Map<String,String> packset;private final boolean workshop;
        private FileWitness(Path p,Object k,Map<String,String> m,boolean w){directory=p;directoryKey=k;packset=m;workshop=w;}
        Path directory(){return directory;}
        boolean exact(){return (workshop?WORKSHOP_FILES:FILES).equals(packset)&&directoryKey!=null;}
        boolean workshop(){return workshop;}
    }
    static final class NativeRead {
        private final MinecraftServer server;private final FileWitness files;private final int tick;
        private final List<String> orderedEnabled;private final net.minecraft.class_3283 manager;
        private NativeRead(MinecraftServer server,FileWitness files,int tick,List<String> order,net.minecraft.class_3283 manager){
            this.server=server;this.files=files;this.tick=tick;this.orderedEnabled=List.copyOf(order);this.manager=manager;
        }
        boolean exact(MinecraftServer s,long t){
            return s!=null&&server==s&&tick==t&&files.exact()&&orderedEnabled.size()>=32
                &&s.method_18854()&&s.method_3780()==tick&&s.method_3836()==manager
                &&exactOrder(manager.method_29206(),manager.method_29210(),manager.method_14444().stream().map(p->p.method_14463()).toList(),orderedEnabled,files.workshop?WORKSHOP_IDS:FILE_IDS);
        }
        String geometry(){return LateCommercialRehearsalAdmission.GEOMETRY;}
        String packset(){return files.workshop?LateWorkshopRehearsalAdmission.PACKSET:LateCommercialRehearsalAdmission.PACKSET;}
        boolean workshop(){return files.workshop;}
        List<String> orderedEnabled(){return orderedEnabled;}
    }
    private static void need(boolean v,String message)throws IOException{if(!v)throw new IOException(message);}
    private static Identity identity(Path p)throws IOException{
        var a=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        need(a.isRegularFile()&&!Files.isSymbolicLink(p)&&a.fileKey()!=null,"regular nonalias file required");
        Object links=Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS);
        need(links instanceof Number&&((Number)links).longValue()==1,"hardlinked pack refused");
        return new Identity(a.fileKey(),a.size(),a.lastModifiedTime().toMillis());
    }
    private static String hash(Path p)throws IOException{
        try{
            var digest=MessageDigest.getInstance("SHA-256");
            try(InputStream in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){
                byte[] buf=new byte[65536];int n;
                while((n=in.read(buf))!=-1)digest.update(buf,0,n);
            }
            return HexFormat.of().formatHex(digest.digest());
        }catch(NoSuchAlgorithmException impossible){throw new IllegalStateException(impossible);}
    }
    private static Set<String> names(Path dir)throws IOException{
        try(var paths=Files.list(dir)){return Set.copyOf(paths.map(p->p.getFileName().toString()).toList());}
    }
    static FileWitness scanOffThread(Path dir)throws IOException{return scan(dir,false);}
    static FileWitness scanWorkshopOffThread(Path dir)throws IOException{return scan(dir,true);}
    private static FileWitness scan(Path dir,boolean workshop)throws IOException {
        var expected=workshop?WORKSHOP_FILES:FILES;
        need(dir!=null&&dir.isAbsolute()&&dir.equals(dir.toRealPath())&&!Files.isSymbolicLink(dir),"canonical pack directory required");
        var a=Files.readAttributes(dir,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        need(a.isDirectory()&&a.fileKey()!=null&&names(dir).equals(expected.keySet()),"wrong exact 31 pack directory");
        var ids=new java.util.HashMap<String,Identity>();
        for(var e:expected.entrySet()){
            Path p=dir.resolve(e.getKey());Identity first=identity(p);
            need(e.getValue().equals(hash(p))&&first.equals(identity(p)),"pack changed or wrong bytes "+e.getKey());
            ids.put(e.getKey(),first);
        }
        need(names(dir).equals(expected.keySet())&&a.fileKey().equals(Files.readAttributes(dir,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey()),"pack directory changed");
        for(var e:ids.entrySet())need(e.getValue().equals(identity(dir.resolve(e.getKey()))),"pack changed after read");
        return new FileWitness(dir,a.fileKey(),expected,workshop);
    }
    static boolean exactOrder(Collection<String> available,Collection<String> enabledIds,List<String> actualOrder,List<String> approvedOrder){
        return exactOrder(available,enabledIds,actualOrder,approvedOrder,FILE_IDS);
    }
    static boolean exactWorkshopOrder(Collection<String> available,Collection<String> enabledIds,List<String> actualOrder,List<String> approvedOrder){
        return exactOrder(available,enabledIds,actualOrder,approvedOrder,WORKSHOP_IDS);
    }
    private static boolean exactOrder(Collection<String> available,Collection<String> enabledIds,List<String> actualOrder,List<String> approvedOrder,List<String> expected){
        if(available==null||enabledIds==null||actualOrder==null||approvedOrder==null||!actualOrder.equals(approvedOrder)
            ||actualOrder.size()!=new HashSet<>(actualOrder).size()||!actualOrder.contains("vanilla")
            ||!new HashSet<>(enabledIds).equals(new HashSet<>(actualOrder))||enabledIds.size()!=actualOrder.size()
            ||!actualOrder.stream().allMatch(s->s!=null&&s.matches("[A-Za-z0-9_.:/-]{1,180}")))return false;
        List<String> file=actualOrder.stream().filter(s->s.startsWith("file/")).toList();
        Set<String> offered=new HashSet<>();for(String s:available){if(s==null)return false;if(s.startsWith("file/"))offered.add(s);}
        return file.equals(expected)&&offered.equals(Set.copyOf(expected))&&new HashSet<>(available).containsAll(actualOrder);
    }
    /** The approved complete order must be independently signed by the future
     * host. Registry observation cannot authorize itself; disk and native load
     * evidence are distinct and reload invalidates the latter. */
    static NativeRead observe(MinecraftServer s,FileWitness files,List<String> approvedOrder,int tick){
        if(s==null||files==null||!files.exact()||!s.method_18854()||!s.method_3860()||!s.method_3828()
            ||!s.method_43500()||s.method_3724()||s.method_3780()!=tick)return null;
        try{
            var expected=s.method_27050(class_5218.field_24186).toAbsolutePath().normalize();
            if(!expected.equals(files.directory))return null;
            var m=s.method_3836();if(m==null)return null;
            var order=new ArrayList<String>();for(var p:m.method_14444())order.add(p.method_14463());
            var available=m.method_29206();var ids=m.method_29210();
            if(!exactOrder(available,ids,order,approvedOrder,files.workshop?WORKSHOP_IDS:FILE_IDS)||s.method_3780()!=tick)return null;
            return new NativeRead(s,files,tick,order,m);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
}
