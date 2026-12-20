package origins.windfold;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.Objects;
import java.util.UUID;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.class_8150;
import net.minecraft.class_8609;
import net.minecraft.class_9015;

/** Unregistered: native exact observation wraps a single ticketed canonical shared-pool poll. */
final class WindfoldStormfernAuthority {
    static final String TERRAIN="10d9509c52574a9783153b81a9800139f20789dce963ad84fbb316c4b464992a";
    static final String PACK="31501cdd433ec5f739a70bf724336a590b3f41a7d32ae0fccaed7fc8a057ae3f";
    static final String SCOPED_PACK="618fa4f0ad6f0752477deb6c3ce3f633c2123f6a1e69467d781c9779a312d454";
    enum Face {
        SHELF("shelf",1,2563,98,-953,2564,98,-955,"moss_block"),
        CLAY("clay",2,2538,103,-968,2538,103,-970,"moss_block"),
        BANK("bank",3,2502,110,-961,2500,111,-960,"andesite");
        final String key,soil;
        final int number,x,y,z,fx,fy,fz;
        Face(String key,int number,int x,int y,int z,int fx,int fy,int fz,String soil){
            this.key=key;this.number=number;this.x=x;this.y=y;this.z=z;this.fx=fx;this.fy=fy;this.fz=fz;this.soil=soil;
        }
    }
    interface Host {
        /** A reviewed host must certify current account/session and the exact issued Tier I held tool
         * instance, original actor/marker identities, authorized close workface and exact pack/world.
         * No raw tag, profile score alone, draft marker, offline localhost or fixture authority.
         */
        boolean currentIssuedSeat(class_3218 world,class_3222 actor, UUID account,int issued,
                                  class_8150 marker,UUID markerId,Face face,String region,String pack);
    }
    private final Host host;
    private final String pack;
    private final int minimumWear;
    private final Field transport,attack;
    private final Method tick;
    private final long[] attempted={-1,-1,-1};
    private boolean running;
    private WindfoldStormfernAuthority(Host host,Field transport,Field attack,Method tick,boolean scoped){
        this.host=host;this.transport=transport;this.attack=attack;this.tick=tick;
        this.pack=scoped?SCOPED_PACK:PACK;
        this.minimumWear=scoped?3:1;
    }
    static WindfoldStormfernAuthority offUnlessReviewed(boolean enabled,Host host) throws ReflectiveOperationException{
        return offUnlessReviewed(enabled,host,false);
    }
    static WindfoldStormfernAuthority offUnlessReviewed(boolean enabled,Host host,boolean scoped) throws ReflectiveOperationException{
        if(!enabled)return new WindfoldStormfernAuthority(null,null,null,null,scoped);
        Objects.requireNonNull(host);
        var conn=class_8609.class.getDeclaredField("field_45013");
        var attack=class_8150.class.getDeclaredField("field_42633");
        var time=attack.getType().getDeclaredMethod("comp_1285");
        if(conn.getType()!=class_2535.class||time.getReturnType()!=long.class
                ||!conn.trySetAccessible()||!attack.trySetAccessible())
            throw new IllegalStateException("Exact native attack ABI unavailable");
        return new WindfoldStormfernAuthority(host,conn,attack,time,scoped);
    }
    private static int score(class_3218 world,class_9015 who,String key){
        var board=world.method_8503().method_3845();
        var objective=board.method_1170(key);
        if(objective==null)return Integer.MIN_VALUE;
        var row=board.method_55430(who,objective);
        return row==null?Integer.MIN_VALUE:row.method_55397();
    }
    private static boolean block(class_3218 w,int x,int y,int z,String block){
        return ("minecraft:"+block).equals(class_7923.field_41175.method_10221(
                w.method_8320(new class_2338(x,y,z)).method_26204()).toString());
    }
    private static double sq(double x,double y,double z){return x*x+y*y+z*z;}
    /** Only for the direct native attack observation, outside an existing command queue. */
    boolean sample(class_3218 w,class_3222 a,class_8150 m,Face f){
        if(host==null||w==null||a==null||m==null||f==null||running)return false;
        try {
            var server=w.method_8503();
            if(!server.method_18854()||!server.method_3828()||!server.method_3860()
                    ||w!=server.method_30002()||!w.method_27983().equals(class_1937.field_25179)
                    ||a.method_37908()!=w||m.method_37908()!=w
                    ||server.method_3760().method_14602(a.method_5667())!=a||w.method_14190(m.method_5667())!=m
                    ||!a.method_5805()||!m.method_5805()||!a.method_24828()
                    ||a.field_13974.method_14257().method_8379()!=2)return false;
            var channel=(class_2535)transport.get(a.field_13987);
            if(channel==null||channel.method_10756()||!channel.method_10758())return false;
            long now=w.method_8510();
            if(now<0||now>Integer.MAX_VALUE-512||now<=attempted[f.ordinal()]||
                    m.method_49107()!=a)return false;
            Object event=attack.get(m);
            if(event==null||!Long.valueOf(now).equals(tick.invoke(event))||
                    !m.method_5752().contains("owwf."+f.key))return false;
            double pad=sq(a.method_23317()-f.x-.5,a.method_23318()-f.y,a.method_23321()-f.z-.5);
            double marker=sq(m.method_23317()-f.fx-.5,m.method_23318()-f.fy,m.method_23321()-f.fz-.5);
            double reach=sq(a.method_23317()-m.method_23317(),a.method_23320()-m.method_23318()-.48,
                            a.method_23321()-m.method_23321());
            if(!Double.isFinite(pad)||pad>.30*.30||!Double.isFinite(marker)||marker>.04*.04
                    ||!Double.isFinite(reach)||reach>2.75*2.75||!a.method_6057(m)
                    ||!w.method_8398().method_12123(f.x>>4,f.z>>4)||!w.method_8398().method_12123(f.fx>>4,f.fz>>4)
                    ||!block(w,f.x,f.y-1,f.z,f.soil)||!block(w,f.x,f.y,f.z,"air")||!block(w,f.x,f.y+1,f.z,"air")
                    ||!block(w,f.fx,f.fy-1,f.fz,"moss_block")||!block(w,f.fx,f.fy,f.fz,"fern"))return false;
            int issued=score(w,a,"owrh_id"),wear=score(w,a,"owrh_uses2");
            if(issued<=0||wear<minimumWear||wear>12||score(w,a,"owz_realm")!=2||score(w,a,"owz_entry_safe")!=0
                    ||!host.currentIssuedSeat(w,a,a.method_5667(),issued,m,m.method_5667(),f,TERRAIN,pack))return false;
            var board=server.method_3845();
            var c=board.method_1170("owwf_cap");var seen=board.method_1170("owwf_seen");
            if(c==null||seen==null||score(w,a,"owwf_cap")>0
                    || score(w,class_9015.method_55422("#windfold"),"owwf_gate")!=1)return false;
            attempted[f.ordinal()]=now;
            var cap=board.method_1180(a,c);var clock=board.method_1180(a,seen);
            running=true;
            try {
                clock.method_55410(Math.toIntExact(now));
                cap.method_55410(f.number);
                server.method_3734().method_44252(server.method_3739(),"execute as "+a.method_5667()+" at @s run function origins_canonical_stormfern:windfold/poll/"+f.key);
                return true; // exact submission, not a completed cut, item or harvest
            } finally {
                try{try{cap.method_55410(0);}finally{clock.method_55410(-1);}}finally{running=false;}
            }
        } catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return false;}
    }
}
