package origins.equipment;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.ZipFile;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2509;
import net.minecraft.class_2966;
import net.minecraft.class_7225;
import net.minecraft.class_7887;
import net.minecraft.class_9334;

final class Stage33CompleteSignatureVisualFactoryTest {
    static int n;static void need(boolean x){n++;if(!x)throw new AssertionError("combined signature visual "+n);}static UUID u(int n){return new UUID(0,n);}
    static Stage33BasicVisualStackFactory.Witness witness(UUID o,UUID s,UUID serial,String id,long ep,class_7225.class_7874 lookup,String profile,boolean ok){return new Stage33BasicVisualStackFactory.Witness(o,s,serial,id,ep,9,lookup,profile,Stage33BasicVisualStackFactory.COMPLETE_RESOURCE,Stage33BasicVisualStackFactory.COMPLETE_RESOURCE,Stage33BasicVisualStackFactory.COMPLETE_DATA,true,true,true,ok);}
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();var stock=class_7887.method_46817();byte[] sig=Files.readAllBytes(Path.of(args[0])),basic=Files.readAllBytes(Path.of(args[1])),resource=Files.readAllBytes(Path.of(args[2])),data=Files.readAllBytes(Path.of(args[3])),pilot=Files.readAllBytes(Path.of(args[4]));
        var oldIndex=new Stage33SignatureNativeFactory.Index(sig);var fullIndex=JsonParser.parseString(new String(basic,StandardCharsets.UTF_8)).getAsJsonObject();try(var z=new ZipFile(args[3])){for(var e:Collections.list(z.entries()))if(e.getName().startsWith("data/origins_signature_wear/trim_pattern/")){var p=JsonParser.parseString(new String(z.getInputStream(e).readAllBytes(),StandardCharsets.UTF_8)).getAsJsonObject();fullIndex.getAsJsonObject("patterns").add(p.get("asset_id").getAsString(),p);}}
        var lookup=Stage33BasicVisualStackFactoryTest.registry(stock,fullIndex,Path.of(args[5]));var ops=lookup.method_57093(class_2509.field_11560);var factory=new Stage33CompleteSignatureVisualFactory(sig,basic,resource,data,pilot);var owner=u(1);var session=u(2);var kp=KeyPairGenerator.getInstance("Ed25519");var keys=new KeyPair[]{kp.generateKeyPair(),kp.generateKeyPair(),kp.generateKeyPair()};var pub=new Stage33CompleteVisualAuthority.Keys(keys[0].getPublic(),keys[1].getPublic(),keys[2].getPublic());
        Stage33CompleteVisualAuthority.Proof proof=(o,s,serial,id,g,ep)->Stage33CompleteVisualAuthorityTest.signed(keys,witness(o,s,serial,id,ep,lookup,Stage33CompleteSignatureVisualFactory.PROFILE,true),g);
        var seat=factory.open(owner,session,9,lookup,proof,pub);need(seat!=null&&factory.eligible().size()==79&&!Stage33CompleteSignatureVisualFactory.mounted());need(factory.open(owner,session,9,stock,proof,pub)==null);need(factory.open(owner,session,9,lookup,proof,new Stage33CompleteVisualAuthority.Keys(keys[0].getPublic(),keys[0].getPublic(),keys[2].getPublic()))==null);
        int serial=100,issued=0,held=0,wear=0;String track="origins_signature:f028/trackplate_greaves";
        for(String id:oldIndex.identities()){
            var ss=u(serial++);int grade=track.equals(id)?1:2;var c=factory.detached(seat,id,owner,ss,grade,1);var old=Stage33SignatureNativeFactory.detached(oldIndex,id,owner,ss,grade,1);
            if(!factory.eligible().contains(id)){need(c==null&&old==null);held++;continue;}
            need(c!=null&&old!=null&&factory.exact(seat,c)&&!factory.exact(seat,old));need(!class_1799.method_31577(c,old)&&Stage33GearSlotProjection.identity(c).equals(Stage33GearSlotProjection.identity(old))&&!Stage33GearOperationReceipt.itemDigest(c,lookup).equals(Stage33GearOperationReceipt.itemDigest(old,lookup)));var dec=class_1799.field_24671.parse(ops,class_1799.field_24671.encodeStart(ops,c).getOrThrow()).getOrThrow();need(factory.exact(seat,dec));
            if(id.equals(track)){need(c.method_57824(class_9334.field_49644)!=null&&c.method_57824(class_9334.field_49607)!=null);wear++;var inv=Stage33BasicVisualStackFactoryTest.empty();inv[36]=c;need(NativeEquipmentEvidence.observeCustody(i->inv[i],owner,ss,1,c,lookup)!=null&&NativeEquipmentEvidence.observeCustody(i->inv[i],owner,ss,1,old,lookup)==null);var strip=c.method_7972();strip.method_57381(class_9334.field_49607);need(!factory.exact(seat,strip));}
            else need(c.method_57824(class_9334.field_49644)==null&&c.method_57824(class_9334.field_49607)==null);issued++;
        }
        need(issued==79&&held==27&&wear==1);need(factory.detached(seat,track,owner,u(991),2,1)==null&&factory.detached(seat,track,owner,u(992),3,1)==null);need(factory.detached(seat,"origins_signature:f033/riveted_oreguard",owner,u(990),2,1)==null);
        for(int mode=0;mode<6;mode++){
            final int v=mode;var bad=factory.open(owner,session,9,lookup,(o,s,ss,id,g,ep)->{var w=witness(v==0?u(900):o,s,ss,id,v==1?ep+1:ep,lookup,v==2?Stage33BasicVisualStackFactory.COMPLETE_PROFILE:Stage33CompleteSignatureVisualFactory.PROFILE,v!=3);var x=Stage33CompleteVisualAuthorityTest.signed(keys,w,v==4?3:g);if(v==5)return new Stage33CompleteVisualAuthority.Signed(w,g,x.resourceSignature(),x.registrySignature(),x.registrySignature());return x;},pub);need(bad!=null&&factory.detached(bad,track,owner,u(810+v),1,1)==null);
        }
        try{new Stage33CompleteSignatureVisualFactory(sig,basic,resource,data,new byte[5]);throw new AssertionError("bad pilot accepted");}catch(IllegalArgumentException expected){n++;}
        System.out.println("PASS "+n+" exact complete signature authority checks: 79 detached eligible visual titles, 27 refused incl Guardian and unresolved; one F028 registered outer trim, old title fingerprint refused, no native issue/mount");
    }
}
