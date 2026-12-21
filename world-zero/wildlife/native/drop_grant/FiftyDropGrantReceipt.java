package origins.wilddrops;
import com.mojang.serialization.JsonOps;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.io.ByteArrayInputStream;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_2509;
import net.minecraft.class_6903;
import net.minecraft.class_7225;

/** Separate exact stage33 same-file item grant marker and detached readback. */
final class FiftyDropGrantReceipt {
    static final String ID="origins:fifty_drop_grant";
    static final String DOMAIN="ORIGINS/FIFTY-DROP-GRANT/1";
    record Mark(UUID owner,UUID session,UUID world,UUID deployment,String geometry,String stage,String packset,String slotPolicy,String claim,String intent,String entitlement,String family,String slot,long generation,String terminal,String policy,List<NativeDropCapacityRead.Placement> placements,String inventoryBefore,String inventoryAfter,long revision,int selected){Mark{placements=placements==null?null:List.copyOf(placements);}}
    record Id(UUID owner,UUID session,UUID world,UUID deployment,String geometry,String stage,String packset,String slotPolicy,String claim,String intent,String entitlement){}
    record Detail(String family,String slot,long generation,String terminal,String policy,List<NativeDropCapacityRead.Placement> placements,String inventoryBefore,String inventoryAfter,long revision,int selected){}
    static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    static boolean h(String v){return v!=null&&v.matches("[0-9a-f]{64}")&&!v.equals("0".repeat(64));}
    static String sha(byte[] v){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(v));}catch(Exception e){throw new AssertionError(e);}}
    static String hexid(UUID u){return u.toString().replace("-","");}
    static final Codec<UUID> U=Codec.STRING.comapFlatMap(v->{try{var u=UUID.fromString(v);return id(u)&&v.equals(u.toString())?DataResult.success(u):DataResult.error(()->"bad UUID");}catch(RuntimeException e){return DataResult.error(()->"bad UUID");}},UUID::toString);
    static final Codec<NativeDropCapacityRead.Placement> PLACE=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("item").forGetter(NativeDropCapacityRead.Placement::item),Codec.INT.fieldOf("slot").forGetter(NativeDropCapacityRead.Placement::slot),Codec.INT.fieldOf("prior").forGetter(NativeDropCapacityRead.Placement::priorCount),Codec.INT.fieldOf("after").forGetter(NativeDropCapacityRead.Placement::newCount)).apply(x,NativeDropCapacityRead.Placement::new));
    static final Codec<Id> IC=RecordCodecBuilder.create(x->x.group(U.fieldOf("owner").forGetter(Id::owner),U.fieldOf("session").forGetter(Id::session),U.fieldOf("world").forGetter(Id::world),U.fieldOf("deployment").forGetter(Id::deployment),Codec.STRING.fieldOf("geometry").forGetter(Id::geometry),Codec.STRING.fieldOf("stage").forGetter(Id::stage),Codec.STRING.fieldOf("packset").forGetter(Id::packset),Codec.STRING.fieldOf("slot_policy").forGetter(Id::slotPolicy),Codec.STRING.fieldOf("claim").forGetter(Id::claim),Codec.STRING.fieldOf("intent").forGetter(Id::intent),Codec.STRING.fieldOf("entitlement").forGetter(Id::entitlement)).apply(x,Id::new));
    static final Codec<Detail> DC=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("family").forGetter(Detail::family),Codec.STRING.fieldOf("slot").forGetter(Detail::slot),Codec.LONG.fieldOf("generation").forGetter(Detail::generation),Codec.STRING.fieldOf("terminal").forGetter(Detail::terminal),Codec.STRING.fieldOf("policy").forGetter(Detail::policy),PLACE.listOf(1,2).fieldOf("placements").forGetter(Detail::placements),Codec.STRING.fieldOf("before").forGetter(Detail::inventoryBefore),Codec.STRING.fieldOf("after").forGetter(Detail::inventoryAfter),Codec.LONG.fieldOf("revision").forGetter(Detail::revision),Codec.INT.fieldOf("selected").forGetter(Detail::selected)).apply(x,Detail::new));
    static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(IC.fieldOf("identity").forGetter(m->new Id(m.owner,m.session,m.world,m.deployment,m.geometry,m.stage,m.packset,m.slotPolicy,m.claim,m.intent,m.entitlement)),DC.fieldOf("detail").forGetter(m->new Detail(m.family,m.slot,m.generation,m.terminal,m.policy,m.placements,m.inventoryBefore,m.inventoryAfter,m.revision,m.selected))).apply(x,(i,d)->new Mark(i.owner,i.session,i.world,i.deployment,i.geometry,i.stage,i.packset,i.slotPolicy,i.claim,i.intent,i.entitlement,d.family,d.slot,d.generation,d.terminal,d.policy,d.placements,d.inventoryBefore,d.inventoryAfter,d.revision,d.selected))).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid stage33 grant"));
    static String intent(Mark m){return sha(("[\"origins/native-redemption/v1\",\""+hexid(m.world)+"\",\""+m.claim+"\",\""+hexid(m.owner)+"\",\""+m.entitlement+"\"]").getBytes(StandardCharsets.US_ASCII));}
    static FiftyDropCapacityRead.Seat seat(Mark m){return new FiftyDropCapacityRead.Seat(m.owner,m.session,m.world,m.deployment,0,m.revision);}
    static List<NativeDropCapacityRead.Row> rows(Mark m){return m.placements.stream().map(x->new NativeDropCapacityRead.Row(x.item(),1)).toList();}
    static boolean valid(Mark m){
        if(m==null||!id(m.owner)||!id(m.session)||!id(m.world)||!id(m.deployment)||new HashSet<>(List.of(m.owner,m.session,m.world,m.deployment)).size()!=4||!FiftyDropCapacityRead.GEOMETRY.equals(m.geometry)||!FiftyDropCapacityRead.STAGE.equals(m.stage)||!FiftyDropCapacityRead.PACKSET.equals(m.packset)||!FiftyDropCapacityRead.SLOT_POLICY.equals(m.slotPolicy)||!FiftyDropCapacityRead.LOOT_POLICY.equals(m.policy)||!h(m.claim)||!h(m.intent)||!h(m.entitlement)||!h(m.terminal)||!h(m.inventoryBefore)||!h(m.inventoryAfter)||m.inventoryBefore.equals(m.inventoryAfter)||m.family==null||!m.family.matches("F[0-9]{3}")||m.slot==null||m.generation<1||m.revision<0||m.selected<0||m.selected>8||m.placements==null||m.placements.isEmpty()||m.placements.size()>2)return false;
        String prev="";var used=new HashSet<Integer>();for(var p:m.placements){if(p==null||p.item()==null||!p.item().matches("origins:[a-z][a-z0-9_]{0,63}")||p.item().compareTo(prev)<=0||p.slot()<0||p.slot()>=36||!used.add(p.slot())||p.priorCount()<0||p.priorCount()>=64||p.newCount()!=p.priorCount()+1)return false;prev=p.item();}
        try{return intent(m).equals(m.intent)&&FiftyDropCapacityRead.claimKey(seat(m),m.slot,m.generation,m.terminal).equals(m.claim)&&NativeDropCapacityRead.digest(m.claim,m.owner,m.policy,rows(m)).equals(m.entitlement);}catch(RuntimeException e){return false;}
    }
    static boolean descriptor(AttachmentType<Mark> type){return type!=null&&type.identifier().toString().equals(ID)&&type.isPersistent()&&!type.isSynced()&&type.copyOnDeath()&&type.persistenceCodec()==CODEC;}
    static String inventoryDigest(class_1799[] items,class_7225.class_7874 registry){if(items==null||items.length!=41||registry==null)return null;try{var a=new JsonArray();var ops=class_6903.method_46632(JsonOps.INSTANCE,registry);for(var item:items){if(item==null)return null;if(item.method_7960())a.add(com.google.gson.JsonNull.INSTANCE);else a.add(class_1799.field_24671.encodeStart(ops,item).getOrThrow());}return sha(a.toString().getBytes(StandardCharsets.UTF_8));}catch(RuntimeException|LinkageError e){return null;}}
    static class_1799[] project(Mark m,class_1799[] before,FiftyDropCapacityRead.Index index,class_7225.class_7874 registry){
        if(!valid(m)||index==null||before==null||before.length!=41||!m.inventoryBefore.equals(inventoryDigest(before,registry)))return null;
        try{var claim=new FiftyDropCapacityRead.Claim(m.claim,m.entitlement,m.owner,m.family,m.slot,m.generation,m.terminal,m.policy,rows(m));if(!index.admits(seat(m),claim))return null;
            var ops=class_6903.method_46632(JsonOps.INSTANCE,registry);var arrivals=rows(m).stream().map(x->index.decode(ops,x.id())).toList();var plan=NativeDropCapacityRead.plan(Arrays.asList(Arrays.copyOf(before,36)),rows(m),arrivals);if(plan.isEmpty()||!plan.get().equals(m.placements))return null;
            var next=before.clone();for(int i=0;i<m.placements.size();i++){var q=m.placements.get(i);next[q.slot()]=q.priorCount()==0?arrivals.get(i).method_7972():before[q.slot()].method_46651(q.newCount());}
            return m.inventoryAfter.equals(inventoryDigest(next,registry))?next:null;
        }catch(RuntimeException|LinkageError e){return null;}
    }
    static Mark extract(class_2487 root,AttachmentType<Mark> type,class_7225.class_7874 registry){if(!descriptor(type)||root==null||!root.method_10573("fabric:attachments",10))return null;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var d=AttachmentSerializingImpl.deserializeAttachmentData(isolated,registry);Object v=d==null?null:d.get(type);return v instanceof Mark m&&valid(m)?m:null;}
    static class_2487 fixtureRoot(class_2487 root,Mark mark,AttachmentType<Mark> type,class_7225.class_7874 reg){if(!descriptor(type)||!valid(mark))throw new IllegalArgumentException("wrong fixture");var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,mark);var encoded=new class_2487();AttachmentSerializingImpl.serializeAttachmentData(encoded,reg,map);var copy=root.method_10553();var retained=copy.method_10562("fabric:attachments");retained.method_10566(ID,encoded.method_10562("fabric:attachments").method_10580(ID));copy.method_10566("fabric:attachments",retained);if(!mark.equals(extract(copy,type,reg)))throw new IllegalArgumentException("native marker roundtrip");return copy;}
    static class_1799[] inventory(class_2487 root,UUID owner,int selected,class_7225.class_7874 registry){try{if(root==null||!root.method_10573("DataVersion",3)||root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!root.method_25926("UUID").equals(owner)||!root.method_10573("SelectedItemSlot",3)||root.method_10550("SelectedItemSlot")!=selected||!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return null;var out=new class_1799[41];Arrays.fill(out,class_1799.field_8037);var seen=new boolean[41];var ops=registry.method_57093(class_2509.field_11560);for(var raw:list){if(!(raw instanceof class_2487 n)||!n.method_10573("Slot",1))return null;int slot=Byte.toUnsignedInt(n.method_10571("Slot")),i=slot<36?slot:slot>=100&&slot<=103?slot-64:slot==150?40:-1;if(i<0||seen[i])return null;seen[i]=true;out[i]=class_1799.field_24671.parse(ops,n).getOrThrow();if(out[i].method_7960())return null;}return out;}catch(RuntimeException|LinkageError e){return null;}}
    static boolean same(class_1799[] a,class_1799[] b){if(a==null||b==null||a.length!=41||b.length!=41)return false;for(int i=0;i<41;i++)if(!class_1799.method_7973(a[i],b[i]))return false;return true;}
    record Ticket(Mark mark,class_1799[] before,Path playerdata,class_7225.class_7874 registry,Thread nativeThread){Ticket{before=Arrays.stream(before).map(class_1799::method_7972).toArray(class_1799[]::new);}@Override public class_1799[] before(){return Arrays.stream(before).map(class_1799::method_7972).toArray(class_1799[]::new);}}
    interface Frozen{boolean stillFrozen(Ticket t);}
    static final class Durable{private final Mark mark;private final String sha;private Durable(Mark m,String s){mark=m;sha=s;}Mark mark(){return mark;}String fileSha(){return sha;}}
    static Durable readback(Ticket t,AttachmentType<Mark> type,FiftyDropCapacityRead.Index index,Frozen host)throws Exception{
        if(t==null||type==null||host==null||t.nativeThread==Thread.currentThread()||!valid(t.mark)||!descriptor(type)||!host.stillFrozen(t))return null;
        Path dir=t.playerdata;if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!dir.getFileName().toString().equals("playerdata")||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
        Path p=dir.resolve(t.mark.owner+".dat");if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.toRealPath().equals(p)||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;var pre=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(pre.fileKey()==null||pre.size()<1||pre.size()>8*1024*1024)return null;byte[] raw;
        try(var ch=FileChannel.open(p,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)pre.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=pre.size())return null;raw=b.array();}try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var post=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!pre.fileKey().equals(post.fileKey())||pre.size()!=post.size()||!pre.lastModifiedTime().equals(post.lastModifiedTime())||!Arrays.equals(raw,Files.readAllBytes(p)))return null;
        var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024));var expected=project(t.mark,t.before(),index,t.registry);var after=inventory(root,t.mark.owner,t.mark.selected,t.registry);return t.mark.equals(extract(root,type,t.registry))&&same(expected,after)&&host.stillFrozen(t)?new Durable(t.mark,sha(raw)):null;
    }
    static String wirePrefix(Mark m){if(!valid(m))throw new IllegalArgumentException("wrong grant mark");String placements=m.placements.stream().map(x->x.item()+":"+x.slot()+":"+x.priorCount()+":"+x.newCount()).collect(java.util.stream.Collectors.joining(","));return String.join("|",DOMAIN,m.geometry,m.stage,m.packset,m.slotPolicy,hexid(m.deployment),hexid(m.world),m.claim,m.intent,m.entitlement,hexid(m.owner),hexid(m.session),m.slot,Long.toString(m.generation),m.terminal,m.policy,placements,m.inventoryBefore,m.inventoryAfter,Long.toString(m.revision),Integer.toString(m.selected));}
    static String sign(Durable proof,byte[] key)throws Exception{if(proof==null||key==null||key.length!=32)throw new IllegalArgumentException("independent durable receipt required");int any=0;for(byte b:key)any|=b;if(any==0)throw new IllegalArgumentException("no default key");String payload=wirePrefix(proof.mark)+"|"+proof.sha;var mac=javax.crypto.Mac.getInstance("HmacSHA256");mac.init(new javax.crypto.spec.SecretKeySpec(key,"HmacSHA256"));return payload+"\t"+HexFormat.of().formatHex(mac.doFinal(payload.getBytes(StandardCharsets.US_ASCII)));}
}
