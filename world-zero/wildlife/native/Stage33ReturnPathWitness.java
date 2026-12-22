package origins.nativeproof;

import com.google.gson.GsonBuilder;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;

/** Detached, same-original-session native checkpoint observer. Exact
 * checkpoint geometry is independent from the actual live tick proof.
 * No event authority or native mount is supplied here. */
final class Stage33ReturnPathWitness {
    static final String CATALOG="b756aa39e423e4eaa695a7debaaa9dbe7f6fee4ca7159d83651e25cbec413105";
    static final String GEOMETRY_PROOF="0fd512cc052e3d2961a01a84dd9c51080e6cb60d4319b3739157c1d6c28b45ed";
    static final String COMPARISON="4dd444a27d7f2fca1c92cfccc7abf8cb3c800fdb91a87b7ce90a9f52b5543cea";
    record Pad(int x,int y,int z,String support) {
        List<Object> wire(){return List.of(x,y,z,support);}
    }
    record Route(String site,String qualification,String region,String regionSha,int edges,List<Pad> pads) {
        Route { pads=List.copyOf(pads); }
    }
    static final Map<String,Route> ROUTES=Map.ofEntries(
        Map.entry("moraine",new Route("moraine","guardian","region/r.-4.-3.mca","04b6728310de84ceb90a4deacaf4ec47b7affc6270f14849b01e9b9220dca28d",1,List.of(new Pad(-1785,81,-1110,"andesite"), new Pad(-1786,81,-1110,"tuff")))),
        Map.entry("reedglass",new Route("reedglass","guardian","region/r.2.1.mca","6930c963086ad47162882595c6044fdb3554adc3dcb8a79b9d181f31481c0b3b",15,List.of(new Pad(1509,69,672,"stone_bricks"), new Pad(1503,69,681,"polished_tuff")))),
        Map.entry("cinderline",new Route("cinderline","guardian","region/r.-4.2.mca","6046a0d849605e49bac89797b9c9ce9c2d447be618778b950e79041bdfb2e644",1,List.of(new Pad(-1788,99,1269,"tuff"), new Pad(-1789,99,1269,"basalt")))),
        Map.entry("iceglass",new Route("iceglass","guardian","region/r.-3.-4.mca","f9d6789ef343b12c62f9b08dcd79ac405b5a19cd50d244a420936072ba1ba35d",1,List.of(new Pad(-1445,122,-1919,"cyan_terracotta"), new Pad(-1446,122,-1919,"andesite")))),
        Map.entry("fulgar",new Route("fulgar","guardian","region/r.4.0.mca","f770800543b19641c8e2794917d7c65ee5b615d78e592daba32e65161a3d751c",12,List.of(new Pad(2426,113,227,"tuff_bricks"), new Pad(2425,113,238,"tuff_bricks")))),
        Map.entry("blackglass",new Route("blackglass","guardian","region/r.-3.4.mca","ee3ac4ef0364a0db7ba004bd3b7e13fa8ffcb3a4aa612c64a82047b4e635283a",1,List.of(new Pad(-1175,101,2071,"tuff"), new Pad(-1175,101,2072,"blackstone")))),
        Map.entry("whiteout",new Route("whiteout","egg","region/r.-2.-5.mca","92ae5f621fcc043bf0395b52a446eefd3d28cad74c80599ed1000360d38900b8",172,List.of(new Pad(-605,162,-2253,"polished_andesite"), new Pad(-605,162,-2243,"polished_andesite"), new Pad(-639,156,-2246,"andesite"), new Pad(-675,156,-2325,"andesite"), new Pad(-675,156,-2326,"andesite"), new Pad(-675,156,-2327,"polished_tuff")))),
        Map.entry("thunderhead",new Route("thunderhead","egg","region/r.3.-2.mca","cd40dff1a6e5ec62fcc113590fc6c85cfe0f89a5d13a3a4a27b9150c4a18a2ed",70,List.of(new Pad(1918,138,-905,"polished_tuff"), new Pad(1935,138,-899,"polished_tuff"), new Pad(1956,137,-918,"polished_tuff"), new Pad(1962,137,-918,"polished_andesite"), new Pad(1963,137,-918,"tuff")))),
        Map.entry("ashencrown",new Route("ashencrown","egg","region/r.0.4.mca","eb61fe5914b6c1cb419f0e7bc0fcb322fafd680b7bc0f40c0cb85ab94f9a5320",146,List.of(new Pad(195,161,2141,"smooth_basalt"), new Pad(195,163,2175,"tuff"), new Pad(171,164,2173,"tuff"), new Pad(147,164,2174,"tuff"), new Pad(126,164,2170,"tuff"), new Pad(105,165,2160,"tuff"), new Pad(104,165,2160,"obsidian")))));
    static byte[] catalogBytes(){
        var table=new TreeMap<String,Object>();
        ROUTES.forEach((name,route)->table.put(name,List.of(route.qualification(),route.pads().stream().map(Pad::wire).toList())));
        return new GsonBuilder().disableHtmlEscaping().create().toJson(table).getBytes(StandardCharsets.US_ASCII);
    }
    record Position(double x,double y,double z) {
        boolean finite(){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z);}
        boolean on(Pad p){return Math.abs(x-p.x()-.5)<=.34&&Math.abs(y-p.y())<=.075&&Math.abs(z-p.z()-.5)<=.34;}
        boolean adjacent(Position p){return Math.hypot(x-p.x,z-p.z)<=1.2&&Math.abs(y-p.y)<=1.25;}
    }
    record Session(Object player,Object listener,Object channel,Object world,int deathCount) {
        boolean valid(){return player!=null&&listener!=null&&channel!=null&&world!=null&&deathCount>=0;}
        boolean same(Session s){return s!=null&&valid()&&s.valid()&&player==s.player&&listener==s.listener&&channel==s.channel&&world==s.world&&deathCount==s.deathCount;}
    }
    record Tick(long saved,Session nativeSession,Position position,boolean authenticated,boolean dry,boolean grounded,Pad exactPad){}
    /** Created exclusively after continuous native samples; package-private
     * wire helpers are not a signer and cannot produce this observation. */
    static final class Observation{
        private final List<Long> marks;private final long samples;private final String traceSha;
        private Observation(List<Long> marks,long samples,String traceSha){this.marks=List.copyOf(marks);this.samples=samples;this.traceSha=traceSha;}
        List<Long> marks(){return marks;}long samples(){return samples;}String traceSha(){return traceSha;}
    }
    private final Route route;private final Session original;private final long qualification,expires;
    private final ArrayList<Long> marks=new ArrayList<>();private Position last;private long latest=-1,lastTick=-1;
    private MessageDigest trace;private boolean done;
    Stage33ReturnPathWitness(Route route,Session original,long qualification,long expires){
        if(route==null||!route.equals(ROUTES.get(route.site()))||original==null||!original.valid()||qualification<0||expires<=qualification||expires-qualification>12000)
            throw new IllegalArgumentException("exact original return scope required");
        this.route=route;this.original=original;this.qualification=qualification;this.expires=expires;
    }
    private static MessageDigest sha(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}}
    void absent(){last=null;lastTick=-1;marks.clear();trace=null;}
    Optional<Observation> observe(Tick t){
        if(done||t==null)return Optional.empty();
        if(t.saved()<=latest){if(t.saved()<latest)absent();return Optional.empty();}
        latest=t.saved();
        if(t.saved()<qualification||t.saved()>=expires||!original.same(t.nativeSession())||!t.authenticated()||!t.dry()||t.position()==null||!t.position().finite()){
            absent();return Optional.empty();
        }
        if(last!=null&&(t.saved()-lastTick!=1||!t.position().adjacent(last)))absent();
        var want=route.pads().get(marks.size());
        boolean marked=t.grounded()&&want.equals(t.exactPad())&&t.position().on(want);
        if(last==null&&!marked)return Optional.empty(); // cannot begin downstream
        if(last==null){
            trace=sha();trace.update("ORIGINS-STAGE33-NATIVE-RETURN-TRACE-V1\n".getBytes(StandardCharsets.US_ASCII));
        }
        // Mutually ordered native callbacks; binary double bits resist textual rounding.
        String row=t.saved()+":"+Long.toHexString(Double.doubleToLongBits(t.position().x()))+":"+
            Long.toHexString(Double.doubleToLongBits(t.position().y()))+":"+Long.toHexString(Double.doubleToLongBits(t.position().z()))+":"+
            (t.grounded()?1:0)+":"+(marked?marks.size():-1)+"\n";
        trace.update(row.getBytes(StandardCharsets.US_ASCII));
        last=t.position();lastTick=t.saved();
        if(marked)marks.add(t.saved());
        if(marks.size()!=route.pads().size())return Optional.empty();
        done=true;var out=new Observation(marks,lastTick-marks.getFirst()+1,HexFormat.of().formatHex(trace.digest()));absent();
        return Optional.of(out);
    }
}
