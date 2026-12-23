package origins.nativeproof;
import java.util.*;
import com.google.gson.*;
/** Four independent exact support-root field site candidates, no generic
 * class hit or broader root/effect approval. */
public final class CorrectedSupportFieldCatalog{
 public static final String MODE="support-bond-field-review-v1",INDEX="e80c788e9e1b6bcc0aad96a700e47b684b37bbd836098720af29919481363647";
 public record Root(String family,String species,int role,String skill,int percent,int castTicks,int cooldownTicks,String affinity,double range){}
 private record Pin(String code,String policy,String realm,int level,String species,String cells,Root root){}
 private static final Map<String,Pin> PINS=Map.ofEntries(
  Map.entry("cinderline-west-ash-fan-ekans/bed-01",new Pin("support_moltres_l3","b1627ba941cdbb066d97f91560209c30845c5b9e2decff8f8b4a3b8bff4a0fab","Moltres",3,"cobblemon:ekans","a5d1f41b72e955ae16d797a2a1d27f26529eeb604407949c716483d5bc74934f",new Root("F074","cobblemon:happiny",5,"SOUTH_PEBBLE_TAP",85,4,80,"normal",11))),
  Map.entry("emberthorn-wash-igglybuff/bed-01",new Pin("support_moltres_l1","70d7644228ba434d9b4a30291d5026dbd2b47c196af9173bbe995833be9824cb","Moltres",1,"cobblemon:igglybuff","cd611d41a170847c35bb3e3105a4eea3550dd998fca58cf26ddc72ceed2d0338",new Root("F074","cobblemon:happiny",5,"SOUTH_PEBBLE_TAP",85,4,80,"normal",11))),
  Map.entry("reedlock-fen-floodgate/bed-01",new Pin("support_zapdos_l3","37ada51af4714cfc65061d5c3364f877d23cc053b9d4288235cc73fde9172c92","Zapdos",3,"cobblemon:weedle","215f76102aa2ffc1522cfec8b7d7a1782356c26ee5d23ab597718d44665c551d",new Root("F061","cobblemon:turtwig",6,"CORRECTED_TURTWIG_RAZOR_LEAF",88,4,100,"grass",6))),
  Map.entry("reedwind-meadows-igglybuff/bed-01",new Pin("support_zapdos_l1","925aac49b698965028bcd7ec045e591c401cb277ebc548bb9494e7b608dd1255","Zapdos",1,"cobblemon:igglybuff","e0884b16aa2852589926758ae31b8c7b07b23c4fa8085cbc3e5283d4e4b5ac45",new Root("F061","cobblemon:turtwig",6,"CORRECTED_TURTWIG_RAZOR_LEAF",88,4,100,"grass",6)))
 );
 public static final class SiteReview{
  private final CorrectedOrdinarySiteCatalog catalog;private final CorrectedOrdinarySiteCatalog.Site site;private final Pin pin;
  private SiteReview(CorrectedOrdinarySiteCatalog c,CorrectedOrdinarySiteCatalog.Site s,Pin p){catalog=c;site=s;pin=p;}
  public CorrectedOrdinarySiteCatalog.Site site(){return site;}public String slot(){return site.slot();}public String policy(){return pin.policy;}public String code(){return pin.code;}public Root root(){return pin.root;}
  boolean exact(CorrectedOrdinarySiteCatalog c){return c==catalog&&c.site(slot())==site;}
 }
 private final Map<String,SiteReview> sites;
 private CorrectedSupportFieldCatalog(Map<String,SiteReview> s){sites=Map.copyOf(s);}
 public Set<String> slots(){return sites.keySet();}public SiteReview site(String slot){return sites.get(slot);}
 public static Root root(String slot){var p=PINS.get(slot);return p==null?null:p.root;}
 public static CorrectedSupportFieldCatalog verify(byte[] index,Map<String,byte[]> reviews,CorrectedOrdinarySiteCatalog original){
  if(index==null||reviews==null||original==null||!reviews.keySet().equals(PINS.keySet())||original.slots().size()!=40)return null;
  try{if(!INDEX.equals(CorrectedOrdinarySiteCatalog.sha(index)))return null;var out=new TreeMap<String,SiteReview>();for(var e:PINS.entrySet()){
   String slot=e.getKey();var pin=e.getValue();var site=original.site(slot);var raw=reviews.get(slot);
   if(site==null||raw==null||!pin.policy.equals(CorrectedOrdinarySiteCatalog.sha(raw))||!pin.realm.equals(site.realm())||pin.level!=site.level()||!pin.species.equals(site.species())||!pin.cells.equals(site.witness()))return null;
   var doc=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject();if(doc.get("nativeActivation").getAsBoolean()||doc.get("rewardsApproved").getAsBoolean()||!MODE.equals(doc.get("mode").getAsString())||!pin.code.equals(doc.get("siteCode").getAsString())||!slot.equals(doc.getAsJsonObject("site").get("slot").getAsString())||!doc.get("gearNeutralRoot").getAsBoolean())return null;
   out.put(slot,new SiteReview(original,site,pin));
  }return out.size()==4?new CorrectedSupportFieldCatalog(out):null;
  }catch(Exception|LinkageError denied){return null;}
 }
}
