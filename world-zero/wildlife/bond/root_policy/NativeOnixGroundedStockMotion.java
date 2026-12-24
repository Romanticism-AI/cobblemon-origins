package origins.partybond.root;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** OFF read-only original Pokemon grounded native travel witness. Optional
 * mixin, no movement/effect writes, no owner cast or threat authority. Only a
 * real enrolled original target may be watched by a future independent host;
 * capturing stock motion is not admission of a target. */
public final class NativeOnixGroundedStockMotion {
    public interface Mounted{}
    public record Point(double x,double y,double z){
        boolean finite(){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z);}
    }
    public static final class Proof{
        private final NativeOnixGroundedStockMotion reader;private final Object operation;private final Point from,to;private final int tick;
        private Proof(NativeOnixGroundedStockMotion reader,Object operation,Point from,Point to,int tick){this.reader=reader;this.operation=operation;this.from=from;this.to=to;this.tick=tick;}
        Object operation(){return operation;}Point from(){return from;}Point to(){return to;}int tick(){return tick;}
        UUID entity(){return reader.entityId;}UUID pokemon(){return reader.pokemonId;}PokemonEntity target(){return reader.target;}
        Object room(){return reader.room;}
    }
    private static final Set<String> STABLE=Set.of("minecraft:stone","minecraft:andesite","minecraft:polished_andesite","minecraft:cobblestone","minecraft:stone_bricks","minecraft:calcite","minecraft:tuff","minecraft:packed_mud","minecraft:basalt","minecraft:polished_basalt","minecraft:deepslate","minecraft:grass_block","minecraft:dirt","minecraft:coarse_dirt","minecraft:rooted_dirt","minecraft:podzol","minecraft:mycelium","minecraft:moss_block","minecraft:blackstone","minecraft:polished_blackstone","minecraft:terracotta","minecraft:bricks","minecraft:clay");
    private static final IdentityHashMap<PokemonEntity,NativeOnixGroundedStockMotion> READERS=new IdentityHashMap<>();
    private final MinecraftServer server;private final class_3218 world;private final PokemonEntity target;
    private final UUID entityId,pokemonId;private final Object room;private final class_238 bounds;
    private record Start(Point from,class_238 body,class_243 requested,int tick,Object operation){}
    private Start pending;private Proof proof;private int last=-1;private boolean closed;
    private NativeOnixGroundedStockMotion(class_3218 w,PokemonEntity p,Object room,class_238 bounds){world=w;server=w.method_8503();target=p;entityId=p.method_5667();pokemonId=p.getPokemon().getUuid();this.room=room;this.bounds=bounds;}
    public static boolean transformed(){return Mounted.class.isAssignableFrom(class_1297.class);}
    static NativeOnixGroundedStockMotion watch(boolean explicit,class_3218 w,PokemonEntity target,Object exactRoom,class_238 bounds){
        if(!explicit||!transformed()||w==null||!w.method_8503().method_18854()||!wild(w,target)||exactRoom==null||bounds==null||!finite(bounds)||!inside(target.method_5829(),bounds)||READERS.size()>=128||READERS.containsKey(target))return null;
        var r=new NativeOnixGroundedStockMotion(w,target,exactRoom,bounds);READERS.put(target,r);return r;
    }
    private static boolean wild(class_3218 w,PokemonEntity e){
        if(w==null||e==null||e.method_37908()!=w||!e.method_5805()||e.method_31481()||w.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone()||e.hasRider())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;
    }
    private boolean live(int t){return !closed&&server.method_18854()&&server.method_3780()==t&&world.method_8503()==server&&wild(world,target)&&entityId.equals(target.method_5667())&&pokemonId.equals(target.getPokemon().getUuid());}
    private static boolean ground(PokemonEntity e){return e.method_24828()&&!e.method_5681()&&!e.method_5799()&&!e.method_5765()&&e.method_5854()==null;}
    private static Point at(PokemonEntity e){var p=e.method_19538();return new Point(p.field_1352,p.field_1351,p.field_1350);}
    private static boolean finite(class_238 b){return Double.isFinite(b.field_1323)&&Double.isFinite(b.field_1322)&&Double.isFinite(b.field_1321)&&Double.isFinite(b.field_1320)&&Double.isFinite(b.field_1325)&&Double.isFinite(b.field_1324);}
    private static boolean inside(class_238 a,class_238 b){return a.field_1323>=b.field_1323&&a.field_1322>=b.field_1322&&a.field_1321>=b.field_1321&&a.field_1320<=b.field_1320&&a.field_1325<=b.field_1325&&a.field_1324<=b.field_1324;}
    /** Exact stock dry travel call chain. Direct calls to Entity.move,
     * arbitrary requested positions, custom lunge, piston or fluid transport
     * never qualify, even if they request MovementType.SELF. */
    private static boolean stock(){
        return StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE).walk(s->{
            var frames=s.limit(32).toList();
            int move=-1,dry=-1,travel=-1,pokemon=-1;
            for(int i=0;i<frames.size();i++){
                var f=frames.get(i);var c=f.getDeclaringClass();var m=f.getMethodName();var d=f.getDescriptor();
                if(c==class_1297.class&&m.equals("method_5784")&&d.equals("(Lnet/minecraft/class_1313;Lnet/minecraft/class_243;)V"))move=i;
                if(move>=0&&c==class_1309.class&&m.equals("method_26318")&&d.equals("(Lnet/minecraft/class_243;F)Lnet/minecraft/class_243;"))dry=i;
                if(dry>=0&&c==class_1309.class&&m.equals("method_6091")&&d.equals("(Lnet/minecraft/class_243;)V"))travel=i;
                if(travel>=0&&c==PokemonEntity.class&&m.equals("method_6091")&&d.equals("(Lnet/minecraft/class_243;)V"))pokemon=i;
                if(pokemon>=0&&c==class_1309.class&&m.equals("method_6007")&&d.equals("()V"))return move<dry&&dry<travel&&travel<pokemon&&pokemon<i;
            }return false;
        });
    }
    public static void head(class_1297 e,class_1313 kind,class_243 delta){
        if(!(e instanceof PokemonEntity p))return;var r=READERS.get(p);if(r==null)return;int t=r.server.method_3780();
        // Every other movement callback in the same tick invalidates proof.
        if(r.last==t){r.pending=null;r.proof=null;return;}
        r.last=t;r.proof=null;r.pending=null;
        if(!r.live(t)||kind!=class_1313.field_6308||delta==null||!stock()||!ground(p))return;
        Point from=at(p);var b=p.method_5829();
        if(!from.finite()||!finite(b)||!inside(b,r.bounds)||!Double.isFinite(delta.field_1352)||!Double.isFinite(delta.field_1351)||!Double.isFinite(delta.field_1350))return;
        r.pending=new Start(from,b,delta,t,new Object());
    }
    public static void tail(class_1297 e,class_1313 kind,class_243 delta){
        if(!(e instanceof PokemonEntity p))return;var r=READERS.get(p);if(r==null)return;var a=r.pending;r.pending=null;
        int t=r.server.method_3780();if(a==null||a.tick!=t||!r.live(t)||kind!=class_1313.field_6308||delta==null||!stock()||!ground(p))return;
        Point to=at(p);var end=p.method_5829();if(!to.finite()||!finite(end)||!inside(end,r.bounds)||to.equals(a.from)||!r.nativeGroundPath(a,end,to))return;
        r.proof=new Proof(r,a.operation,a.from,to,t);
    }
    private boolean nativeGroundPath(Start a,class_238 end,Point to){
        double dx=to.x-a.from.x,dz=to.z-a.from.z;
        if(Math.abs(to.y-a.from.y)>1e-8||Math.hypot(dx,dz)<=1e-8||Math.hypot(dx,dz)>2||Math.abs(a.body.field_1322-Math.rint(a.body.field_1322))>1e-8||a.body.field_1320-a.body.field_1323>4||a.body.field_1324-a.body.field_1321>4||a.body.field_1325-a.body.field_1322>4)return false;
        var swept=new class_238(Math.min(a.body.field_1323,end.field_1323),a.body.field_1322,Math.min(a.body.field_1321,end.field_1321),Math.max(a.body.field_1320,end.field_1320),Math.max(a.body.field_1325,end.field_1325),Math.max(a.body.field_1324,end.field_1324));
        if(!inside(swept,bounds))return false;
        int x0=(int)Math.floor(swept.field_1323),x1=(int)Math.floor(Math.nextDown(swept.field_1320)),z0=(int)Math.floor(swept.field_1321),z1=(int)Math.floor(Math.nextDown(swept.field_1324)),y0=(int)Math.rint(swept.field_1322),y1=(int)Math.floor(Math.nextDown(swept.field_1325));
        if(x1-x0>6||z1-z0>6||y1-y0>4||y0<=world.method_31607()||y1>=world.method_31600())return false;
        var border=world.method_8621();if(!border.method_35317(swept.field_1323,swept.field_1321)||!border.method_35317(swept.field_1320,swept.field_1324))return false;
        for(int x=x0-1;x<=x1+1;x++)for(int z=z0-1;z<=z1+1;z++)if(world.method_14178().method_21730(x>>4,z>>4)==null)return false;
        for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++){
            var chunk=world.method_14178().method_21730(x>>4,z>>4);var support=new class_2338(x,y0-1,z);var block=chunk.method_8320(support);
            if(!block.method_26227().method_15769()||!block.method_26206(world,support,class_2350.field_11036)||!STABLE.contains(class_7923.field_41175.method_10221(block.method_26204()).toString()))return false;
            for(int y=y0;y<=y1;y++){var body=chunk.method_8320(new class_2338(x,y,z));if(!body.method_26215()||!body.method_26227().method_15769())return false;}
        }
        return world.method_8587(target,swept);
    }
    Proof actual(int t){return live(t)&&proof!=null&&proof.tick==t&&at(target).equals(proof.to)&&ground(target)?proof:null;}
    void close(){if(server.method_18854()){closed=true;pending=null;proof=null;READERS.remove(target,this);}}
}
