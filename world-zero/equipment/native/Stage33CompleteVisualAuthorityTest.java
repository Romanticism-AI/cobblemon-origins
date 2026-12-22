package origins.equipment;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.ZipFile;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2509;
import net.minecraft.class_2966;
import net.minecraft.class_7225;
import net.minecraft.class_7887;

final class Stage33CompleteVisualAuthorityTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("combined visual authority "+n);}
    static UUID u(int n){return new UUID(0,n);}
    static Stage33BasicVisualStackFactory.Witness witness(UUID owner,UUID session,UUID serial,String item,long epoch,class_7225.class_7874 lookup,String profile,String resource,String data,boolean approved){
        return new Stage33BasicVisualStackFactory.Witness(owner,session,serial,item,epoch,9,lookup,profile,resource,resource,data,true,true,true,approved);
    }
    static byte[] sign(PrivateKey key,Stage33CompleteVisualAuthority.Signer signer,Stage33BasicVisualStackFactory.Witness w,int grade){
        try{var s=Signature.getInstance("Ed25519");s.initSign(key);s.update(Stage33CompleteVisualAuthority.canonical(signer,w,grade));return s.sign();}catch(Exception e){throw new AssertionError(e);}
    }
    static Stage33CompleteVisualAuthority.Signed signed(KeyPair[] keys,Stage33BasicVisualStackFactory.Witness w,int grade){return new Stage33CompleteVisualAuthority.Signed(w,grade,
        sign(keys[0].getPrivate(),Stage33CompleteVisualAuthority.Signer.RESOURCE,w,grade),sign(keys[1].getPrivate(),Stage33CompleteVisualAuthority.Signer.REGISTRY,w,grade),sign(keys[2].getPrivate(),Stage33CompleteVisualAuthority.Signer.TITLE,w,grade));}
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();var stock=class_7887.method_46817();
        var basic=new Stage33BasicNativeGear.Index(Files.readAllBytes(Path.of(args[0])));byte[] raw=Files.readAllBytes(Path.of(args[1])),item=Files.readAllBytes(Path.of(args[2])),res=Files.readAllBytes(Path.of(args[3])),data=Files.readAllBytes(Path.of(args[4])),complete=Files.readAllBytes(Path.of(args[5])),combinedData=Files.readAllBytes(Path.of(args[6]));
        var oldIndex=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();var fullIndex=oldIndex.deepCopy();
        try(var z=new ZipFile(args[6])){for(var e:Collections.list(z.entries()))if(e.getName().startsWith("data/origins_signature_wear/trim_pattern/")){var p=JsonParser.parseString(new String(z.getInputStream(e).readAllBytes(),StandardCharsets.UTF_8)).getAsJsonObject();fullIndex.getAsJsonObject("patterns").add(p.get("asset_id").getAsString(),p);}}
        var lookup=Stage33BasicVisualStackFactoryTest.registry(stock,fullIndex,Path.of(args[7]));var oldLookup=Stage33BasicVisualStackFactoryTest.registry(stock,oldIndex,Path.of(args[7]));var ops=lookup.method_57093(class_2509.field_11560);
        var legacy=new Stage33BasicVisualStackFactory(raw,basic,item,res,data);var factory=Stage33BasicVisualStackFactory.combined(raw,basic,complete,combinedData);var owner=u(1);var session=u(2);
        var kp=KeyPairGenerator.getInstance("Ed25519");var keys=new KeyPair[]{kp.generateKeyPair(),kp.generateKeyPair(),kp.generateKeyPair()};var pub=new Stage33CompleteVisualAuthority.Keys(keys[0].getPublic(),keys[1].getPublic(),keys[2].getPublic());
        Stage33CompleteVisualAuthority.Proof signed=(o,se,serial,id,g,ep)->signed(keys,witness(o,se,serial,id,ep,lookup,Stage33BasicVisualStackFactory.COMPLETE_PROFILE,Stage33BasicVisualStackFactory.COMPLETE_RESOURCE,Stage33BasicVisualStackFactory.COMPLETE_DATA,true),g);
        Stage33BasicVisualStackFactory.IndependentProof old=(o,se,serial,id,ep)->Stage33BasicVisualStackFactoryTest.proof(o,se,serial,id,ep,lookup,true);
        var seat=factory.openCombined(owner,session,9,lookup,signed,pub);var legacySeat=legacy.open(owner,session,9,lookup,old);need(seat!=null&&legacySeat!=null&&!Stage33BasicVisualStackFactory.mounted());
        need(factory.open(owner,session,9,lookup,old)==null&&legacy.openCombined(owner,session,9,lookup,signed,pub)==null);
        need(factory.openCombined(owner,session,9,oldLookup,signed,pub)==null&&factory.openCombined(owner,session,9,lookup,signed,new Stage33CompleteVisualAuthority.Keys(keys[0].getPublic(),keys[0].getPublic(),keys[2].getPublic()))==null);
        var quality=new SecretKeySpec("q".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");int serial=100;var example="origins_equipment:articuno/frostpine_runewood_staff";
        for(int mode=0;mode<11;mode++){
            final int v=mode;var refused=factory.openCombined(owner,session,9,lookup,(o,se,ss,id,g,ep)->{
                var w=witness(v==0?u(999):o,v==1?u(998):se,v==2?u(997):ss,id,v==3?ep+1:ep,v==4?oldLookup:lookup,v==5?Stage33BasicVisualStackFactory.PROFILE:Stage33BasicVisualStackFactory.COMPLETE_PROFILE,v==6?Stage33BasicVisualStackFactory.ITEM_PACK:Stage33BasicVisualStackFactory.COMPLETE_RESOURCE,v==7?Stage33BasicVisualStackFactory.WEAR_DATA:Stage33BasicVisualStackFactory.COMPLETE_DATA,v!=8);
                var x=signed(keys,w,v==9?g==1?2:1:g);if(v==10){byte[] b=x.resourceSignature();b[0]^=1;return new Stage33CompleteVisualAuthority.Signed(w,g,b,x.registrySignature(),x.titleSignature());}return x;
            },pub);need(refused!=null&&factory.detached(refused,example,owner,u(800+v),2,1,quality)==null);
        }
        var expired=factory.openCombined(owner,session,8,lookup,signed,pub);need(expired!=null&&factory.detached(expired,example,owner,u(899),2,1,quality)==null);
        var badRegistry=factory.openCombined(owner,session,9,lookup,(o,se,ss,id,g,ep)->{var x=signed.current(o,se,ss,id,g,ep);return new Stage33CompleteVisualAuthority.Signed(x.witness(),g,x.resourceSignature(),x.titleSignature(),x.registrySignature());},pub);need(factory.detached(badRegistry,example,owner,u(900),2,1,quality)==null);
        for(var entry:oldIndex.getAsJsonArray("rows")){
            var r=entry.getAsJsonObject();String id=r.get("identity").getAsString();var ss=u(serial++);var c=factory.detached(seat,id,owner,ss,2,1,quality);var o=legacy.detached(legacySeat,id,owner,ss,2,1,quality);var p=Stage33BasicNativeGear.detached(basic,id,owner,ss,2,1,quality);
            need(c!=null&&o!=null&&p!=null&&factory.exact(seat,c,quality)&&legacy.exact(legacySeat,o,quality));need(!factory.exact(seat,o,quality)&&!factory.exact(seat,p,quality)&&!legacy.exact(legacySeat,c,quality));
            need(Stage33GearSlotProjection.identity(c).equals(Stage33GearSlotProjection.identity(o))&&!class_1799.method_31577(c,o));var decoded=class_1799.field_24671.parse(ops,class_1799.field_24671.encodeStart(ops,c).getOrThrow()).getOrThrow();need(factory.exact(seat,decoded,quality));
            need(!Stage33GearOperationReceipt.itemDigest(c,lookup).equals(Stage33GearOperationReceipt.itemDigest(o,lookup)));
        }
        var a=factory.detached(seat,example,owner,u(950),2,1,quality);var legacyExample=legacy.detached(legacySeat,example,owner,u(950),2,1,quality);var ident=Stage33GearSlotProjection.identity(a);
        Stage33GearSlotProjection.Authority combinedTitle=(o,se)->new Stage33GearSlotProjection.Title(ident,a,"a".repeat(64),Stage33GearSlotProjection.STAGE);
        Stage33GearSlotProjection.Authority oldTitle=(o,se)->new Stage33GearSlotProjection.Title(ident,legacyExample,"a".repeat(64),Stage33GearSlotProjection.STAGE);
        var inv=Stage33BasicVisualStackFactoryTest.empty();inv[0]=a;var snap=new Stage33GearSlotProjection.Snapshot(owner,0,inv,Map.of());
        var stats=Stage33BasicNativeGear.projectVisual(basic,snap,combinedTitle,"Mage",1,quality,seat);need(stats!=null&&stats.get("power")>0);
        need(Stage33BasicNativeGear.projectVisual(basic,snap,oldTitle,"Mage",1,quality,seat)==null&&Stage33BasicNativeGear.projectVisual(basic,snap,combinedTitle,"Mage",1,quality,legacySeat)==null&&Stage33BasicNativeGear.project(basic,snap,combinedTitle,"Mage",1,quality)==null);
        inv[0]=legacyExample;snap=new Stage33GearSlotProjection.Snapshot(owner,0,inv,Map.of());need(stats.equals(Stage33BasicNativeGear.projectVisual(basic,snap,oldTitle,"Mage",1,quality,legacySeat))&&Stage33BasicNativeGear.projectVisual(basic,snap,oldTitle,"Mage",1,quality,seat)==null);
        var recipes=new Stage33BasicCraftProjection.Index(Files.readAllBytes(Path.of(args[8])),lookup);
        for(String id:recipes.ids()){
            var r=recipes.recipe(id);var cells=Stage33BasicVisualStackFactoryTest.empty();cells[0]=recipes.common(r.common());cells[0].method_7939(r.commonCount());cells[1]=recipes.template(r.frame(),r.tier());cells[1].method_7939(r.frameCount());int slot=3;
            for(var e:r.reserves().entrySet()){var p=recipes.template(e.getKey().replace("_q1",""),1);p.method_7939(e.getValue());cells[slot++]=p;}cells[40]=recipes.common(r.common());cells[40].method_7939(1);
            var q=new Stage33BasicCraftProjection.Request(owner,u(serial++),id,r.realm(),r.profession(),r.tier(),r.tier());var b=new Stage33GearSlotProjection.Snapshot(owner,0,cells,Map.of());
            var c=Stage33BasicCraftProjection.projectVisual(recipes,basic,q,b,quality,seat);var o=Stage33BasicCraftProjection.projectVisual(recipes,basic,q,b,quality,legacySeat);var p=Stage33BasicCraftProjection.project(recipes,basic,q,b,quality);
            need(c!=null&&o!=null&&p!=null&&c.outputSlot()==o.outputSlot()&&c.grade()==o.grade()&&factory.exact(seat,c.output(),quality));need(!class_1799.method_31577(c.output(),o.output())&&!class_1799.method_31577(c.output(),p.output()));
            for(int i=0;i<41;i++)if(i!=c.outputSlot())need(class_1799.method_31577(c.inventory()[i],o.inventory()[i])&&class_1799.method_31577(c.inventory()[i],p.inventory()[i]));
            var scope=new Stage33GearOperationReceipt.Scope(owner,session,u(3),u(4),u(serial++),Stage33GearOperationReceipt.STAGE,Stage33GearOperationReceipt.GEOMETRY);String beforeHash=Stage33GearOperationReceipt.digest(b,lookup);var ca=new Stage33GearSlotProjection.Snapshot(owner,0,c.inventory(),Map.of());var mark=new Stage33BasicCraftReceipt.Mark(scope,new Stage33BasicCraftReceipt.Detail(id,r.realm(),r.profession(),r.tier(),r.tier(),c.grade(),c.outputSlot(),q.instance(),5,1,beforeHash,Stage33GearOperationReceipt.digest(ca,lookup),Stage33BasicCraftProjection.INDEX,Stage33GearOperationReceipt.itemDigest(c.output(),lookup)));
            need(Stage33BasicCraftReceipt.projectVisual(mark,b,recipes,basic,lookup,quality,seat)!=null&&Stage33BasicCraftReceipt.projectVisual(mark,b,recipes,basic,lookup,quality,legacySeat)==null&&Stage33BasicCraftReceipt.project(mark,b,recipes,basic,lookup,quality)==null);
        }
        try{Stage33BasicVisualStackFactory.combined(raw,basic,item,combinedData);throw new AssertionError("old item archive accepted");}catch(IllegalArgumentException expected){n++;}
        try{Stage33BasicVisualStackFactory.combined(raw,basic,complete,data);throw new AssertionError("old registry archive accepted");}catch(IllegalArgumentException expected){n++;}
        System.out.println("PASS "+n+" exact combined 126 title/stack/craft checks: three independent Ed25519 authorities, old V2 and plain fingerprints rejected, complete registry and no native issue/mount");
    }
}
