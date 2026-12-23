package origins.nativeproof;
import java.util.*;
import com.google.gson.*;
/** Six exact reviewed original ground seats, independently signed per site.
 * The same historical 40-site population/cell witness remains immutable. */
public final class CorrectedClassFieldV3Catalog{
 public static final String MODE="class-field-combat-review-v3",INDEX="87d78ac9d819b74379083c36d24c684063bacd7eef004fee2381f38438139d01";
 private record Pin(String code,String policy,String realm,int level,String species,String cells){}
 private static final Map<String,Pin> PINS=Map.ofEntries(
  Map.entry("cinderline-west-ash-fan-ekans/bed-01",new Pin("moltres_l3","269ede0d171c4638c284f014c3348aee4b5519d5e75dee03b6bb40b1f219e413","Moltres",3,"cobblemon:ekans","a5d1f41b72e955ae16d797a2a1d27f26529eeb604407949c716483d5bc74934f")),
  Map.entry("emberthorn-wash-igglybuff/bed-01",new Pin("moltres_l1","df0cc6facb7734f2b977e263d75421c507ee744936f8b45a3515469cb69434f9","Moltres",1,"cobblemon:igglybuff","cd611d41a170847c35bb3e3105a4eea3550dd998fca58cf26ddc72ceed2d0338")),
  Map.entry("frostpine-hollow/bed-01",new Pin("articuno_l3","234ce1bf0f31cf858422609ee90f9eede8d4c582bf30073d64ef37884e5491bc","Articuno",3,"cobblemon:swinub","dcd02225da0dfc574cdfe58cb2594b5bae2cd6709c6f6bb0297a04889c9931b6")),
  Map.entry("frostwillow-run-igglybuff/bed-01",new Pin("articuno_l1","7ce8b32a0108e021aa194189eff28e825b0ee85ec46c3a178dd682d6b6683fcf","Articuno",1,"cobblemon:igglybuff","bfa4b5db9101411f184dd682efa1001d8c980510f4c8913d5febd4cc6a35115f")),
  Map.entry("reedlock-fen-floodgate/bed-01",new Pin("zapdos_l3","4672648fce91b4532b96cb266c722e1c7d06a866a0624b765c650fa56e092a13","Zapdos",3,"cobblemon:weedle","215f76102aa2ffc1522cfec8b7d7a1782356c26ee5d23ab597718d44665c551d")),
  Map.entry("reedwind-meadows-igglybuff/bed-01",new Pin("zapdos_l1","f29c35667f0e83e0b69f0fe686fa567e65c2d97da20ffa864dcf8310beb7a7b8","Zapdos",1,"cobblemon:igglybuff","e0884b16aa2852589926758ae31b8c7b07b23c4fa8085cbc3e5283d4e4b5ac45"))
 );
 public static final class SiteReview{
  private final CorrectedOrdinarySiteCatalog catalog;private final CorrectedOrdinarySiteCatalog.Site site;private final Pin pin;
  private SiteReview(CorrectedOrdinarySiteCatalog catalog,CorrectedOrdinarySiteCatalog.Site site,Pin pin){this.catalog=catalog;this.site=site;this.pin=pin;}
  public CorrectedOrdinarySiteCatalog.Site site(){return site;}public String slot(){return site.slot();}public String policy(){return pin.policy;}public String code(){return pin.code;}
  boolean exact(CorrectedOrdinarySiteCatalog c){return c==catalog&&c.site(slot())==site;}
 }
 private final Map<String,SiteReview> sites;
 private CorrectedClassFieldV3Catalog(Map<String,SiteReview> sites){this.sites=Map.copyOf(sites);}
 public static boolean reviewedSlot(String slot){return PINS.containsKey(slot);}
 public Set<String> slots(){return sites.keySet();}public SiteReview site(String slot){return sites.get(slot);}
 public static CorrectedClassFieldV3Catalog verify(byte[] index,Map<String,byte[]> reviews,CorrectedOrdinarySiteCatalog original){
  if(index==null||reviews==null||original==null||!reviews.keySet().equals(PINS.keySet())||original.slots().size()!=40)return null;
  try{if(!INDEX.equals(CorrectedOrdinarySiteCatalog.sha(index)))return null;
   var out=new TreeMap<String,SiteReview>();for(var e:PINS.entrySet()){String slot=e.getKey();var pin=e.getValue();var raw=reviews.get(slot);var site=original.site(slot);
    if(raw==null||site==null||!pin.policy.equals(CorrectedOrdinarySiteCatalog.sha(raw))||!pin.realm.equals(site.realm())||site.level()!=pin.level||!pin.species.equals(site.species())||!pin.cells.equals(site.witness()))return null;
    var doc=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject();
    if(doc.get("nativeActivation").getAsBoolean()||doc.get("rewardsApproved").getAsBoolean()||!MODE.equals(doc.get("mode").getAsString())||!pin.code.equals(doc.get("siteCode").getAsString())||!slot.equals(doc.getAsJsonObject("site").get("slot").getAsString()))return null;
    out.put(slot,new SiteReview(original,site,pin));
   }return out.size()==6?new CorrectedClassFieldV3Catalog(out):null;
  }catch(Exception|LinkageError denied){return null;}
 }
}
