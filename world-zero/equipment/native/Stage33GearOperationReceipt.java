package origins.equipment;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.io.*;
import java.security.*;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_2520;
import net.minecraft.class_7225;

/** Exact operation-scoped native equipment receipt. No issuer, runtime registration or stat effects. */
final class Stage33GearOperationReceipt {
    static final String ID="origins:stage33_gear_operation_v1";
    static final String STAGE=Stage33GearSlotProjection.STAGE;
    static final String GEOMETRY="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e";
    record Scope(UUID owner,UUID session,UUID world,UUID deployment,UUID nonce,String stage,String geometry){}
    record Move(String slot,int bag,int selected,boolean equip,UUID instance,long epoch,long revision,long tick,String before,String after){}
    record Mark(Scope scope,Move move){}
    static boolean uuid(UUID u){return u!=null&&(u.getMostSignificantBits()!=0||u.getLeastSignificantBits()!=0);}
    static boolean hash(String s){return s!=null&&s.matches("[a-f0-9]{64}")&&!s.equals("0".repeat(64));}
    static Stage33GearSlotProjection.Slot slot(Mark m){try{return m==null||m.move==null?null:Stage33GearSlotProjection.Slot.valueOf(m.move.slot);}catch(RuntimeException e){return null;}}
    static boolean valid(Mark m){
        if(m==null||m.scope==null||m.move==null)return false;
        var s=m.scope;var v=m.move;var k=slot(m);
        if(!uuid(s.owner)||!uuid(s.session)||!uuid(s.world)||!uuid(s.deployment)||!uuid(s.nonce)||!uuid(v.instance)||
            new HashSet<>(List.of(s.owner,s.session,s.world,s.deployment,s.nonce,v.instance)).size()!=6)return false;
        return STAGE.equals(s.stage)&&GEOMETRY.equals(s.geometry)&&k!=null&&v.bag>=0&&v.bag<36&&v.selected>=0&&v.selected<9&&
            (k.virtual()||k.physical(v.selected)!=v.bag)&&v.epoch>=1&&v.revision>=1&&v.tick>=0&&hash(v.before)&&hash(v.after)&&!v.before.equals(v.after);
    }
    static final Codec<UUID> UUID_CODEC=Codec.STRING.comapFlatMap(s->{
        try{UUID id=UUID.fromString(s);return uuid(id)&&s.equals(id.toString())?DataResult.success(id):DataResult.error(()->"noncanonical UUID");}
        catch(RuntimeException e){return DataResult.error(()->"invalid UUID");}
    },UUID::toString);
    static final Codec<Scope> SCOPE=RecordCodecBuilder.create(x->x.group(
        UUID_CODEC.fieldOf("owner").forGetter(Scope::owner),UUID_CODEC.fieldOf("session").forGetter(Scope::session),
        UUID_CODEC.fieldOf("world").forGetter(Scope::world),UUID_CODEC.fieldOf("deployment").forGetter(Scope::deployment),
        UUID_CODEC.fieldOf("nonce").forGetter(Scope::nonce),Codec.STRING.fieldOf("stage").forGetter(Scope::stage),
        Codec.STRING.fieldOf("geometry").forGetter(Scope::geometry)).apply(x,Scope::new));
    static final Codec<Move> MOVE=RecordCodecBuilder.create(x->x.group(
        Codec.STRING.fieldOf("slot").forGetter(Move::slot),Codec.INT.fieldOf("bag").forGetter(Move::bag),
        Codec.INT.fieldOf("selected").forGetter(Move::selected),Codec.BOOL.fieldOf("equip").forGetter(Move::equip),
        UUID_CODEC.fieldOf("instance").forGetter(Move::instance),Codec.LONG.fieldOf("epoch").forGetter(Move::epoch),
        Codec.LONG.fieldOf("revision").forGetter(Move::revision),Codec.LONG.fieldOf("tick").forGetter(Move::tick),
        Codec.STRING.fieldOf("before").forGetter(Move::before),Codec.STRING.fieldOf("after").forGetter(Move::after)).apply(x,Move::new));
    static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(
        SCOPE.fieldOf("scope").forGetter(Mark::scope),MOVE.fieldOf("move").forGetter(Mark::move)).apply(x,Mark::new))
        .validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid stage33 gear operation"));
    static boolean follows(Mark old,Mark next){
        if(!valid(next))return false;if(old==null)return next.move.revision==1;
        if(!valid(old))return false;
        return old.scope.owner.equals(next.scope.owner)&&old.scope.world.equals(next.scope.world)&&old.scope.deployment.equals(next.scope.deployment)&&
            !old.scope.nonce.equals(next.scope.nonce)&&old.move.revision<Long.MAX_VALUE&&old.move.revision+1==next.move.revision&&old.move.tick<=next.move.tick;
    }
    private static void nbt(DataOutputStream d,class_2520 v,int depth)throws IOException{
        if(depth>32)throw new IOException("nested item data");d.writeByte(v.method_10711());
        if(v instanceof class_2487 c){
            var keys=c.method_10541().stream().sorted().toList();d.writeInt(keys.size());
            for(var k:keys){d.writeUTF(k);nbt(d,c.method_10580(k),depth+1);}
        }else if(v instanceof class_2499 l){d.writeInt(l.size());for(var t:l)nbt(d,t,depth+1);}
        else v.method_10713(d);
    }
    private static final int LIMIT=2*1024*1024;
    private static final class Bounded extends ByteArrayOutputStream {
        @Override public synchronized void write(int b){if(count>=LIMIT)throw new IllegalArgumentException("inventory encoding limit");super.write(b);}
        @Override public synchronized void write(byte[] b,int off,int len){if(len<0||len>LIMIT-count)throw new IllegalArgumentException("inventory encoding limit");super.write(b,off,len);}
    }
    static String itemDigest(class_1799 stack,class_7225.class_7874 registry){
        var id=Stage33GearSlotProjection.identity(stack);
        if(id==null||registry==null)return null;
        try{
            var bytes=new Bounded();var ops=registry.method_57093(class_2509.field_11560);
            try(var out=new DataOutputStream(bytes)){
                out.writeUTF(id.family()==null?"origins/immutable-native-equipment/basic-v1":"origins/immutable-native-equipment/title-v2");
                nbt(out,class_1799.field_24671.encodeStart(ops,stack).getOrThrow(),0);
            }
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes.toByteArray()));
        }catch(IOException|GeneralSecurityException|RuntimeException|LinkageError fail){return null;}
    }
    static String digest(Stage33GearSlotProjection.Snapshot s,class_7225.class_7874 registry){
        if(s==null||registry==null)return null;
        try{
            var ops=registry.method_57093(class_2509.field_11560);var bytes=new Bounded();
            try(var out=new DataOutputStream(bytes)){
                out.writeUTF("origins/stage33-gear-inventory/1");out.writeUTF(s.owner().toString());out.writeInt(s.selected());
                var cells=new ArrayList<class_1799>();for(int i=0;i<41;i++)cells.add(s.stack(i));
                for(var slot:Stage33GearSlotProjection.Slot.values())if(slot.virtual())cells.add(s.slot(slot));
                for(var stack:cells){out.writeBoolean(!stack.method_7960());if(!stack.method_7960())nbt(out,class_1799.field_24671.encodeStart(ops,stack).getOrThrow(),0);}
            }
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes.toByteArray()));
        }catch(IOException|GeneralSecurityException|RuntimeException|LinkageError fail){return null;}
    }
    static Stage33GearSlotProjection.Snapshot project(Mark m,Stage33GearSlotProjection.Snapshot before,
            Stage33GearSlotProjection.Authority title,class_7225.class_7874 registry){
        if(!valid(m)||before==null||!m.scope.owner.equals(before.owner())||m.move.selected!=before.selected()||
            !m.move.before.equals(digest(before,registry)))return null;
        var v=m.move;var s=slot(m);var identity=Stage33GearSlotProjection.identity(v.equip?before.stack(v.bag):before.slot(s));
        if(identity==null||!identity.instance().equals(v.instance)||identity.epoch()!=v.epoch)return null;
        var result=Stage33GearSlotProjection.move(before,s,v.bag,v.equip,title);
        return result!=null&&v.after.equals(digest(result,registry))?result:null;
    }
    static Mark read(class_2487 saved,class_7225.class_7874 registry){
        if(saved==null||registry==null||!saved.method_10573("fabric:attachments",10))return null;
        var holder=saved.method_10562("fabric:attachments");
        if(!holder.method_10573(ID,10))return null;
        var record=holder.method_10562(ID);
        if(!record.method_10541().equals(Set.of("scope","move"))||!record.method_10573("scope",10)||!record.method_10573("move",10))return null;
        var scope=record.method_10562("scope");var move=record.method_10562("move");
        var scopeKeys=Set.of("owner","session","world","deployment","nonce","stage","geometry");
        var moveKeys=Set.of("slot","bag","selected","equip","instance","epoch","revision","tick","before","after");
        if(!scope.method_10541().equals(scopeKeys)||!move.method_10541().equals(moveKeys))return null;
        for(var k:scopeKeys)if(!scope.method_10573(k,8))return null;
        for(var k:List.of("slot","instance","before","after"))if(!move.method_10573(k,8))return null;
        for(var k:List.of("bag","selected"))if(!move.method_10573(k,3))return null;
        for(var k:List.of("epoch","revision","tick"))if(!move.method_10573(k,4))return null;
        if(!move.method_10573("equip",1)||move.method_10571("equip")<0||move.method_10571("equip")>1)return null;
        try{return CODEC.parse(registry.method_57093(class_2509.field_11560),record).getOrThrow();}
        catch(RuntimeException|LinkageError fail){return null;}
    }
    static boolean readback(Mark m,class_2487 root,Stage33GearSlotProjection.Snapshot expected,class_7225.class_7874 registry){
        if(!valid(m)||!m.equals(read(root,registry))||expected==null||!m.move.after.equals(digest(expected,registry)))return false;
        var actual=Stage33GearSavedProjection.read(root,m.scope.owner,registry);
        return actual!=null&&Stage33GearSavedProjection.same(expected,actual)&&m.move.after.equals(digest(actual,registry));
    }
    private Stage33GearOperationReceipt(){}
}
