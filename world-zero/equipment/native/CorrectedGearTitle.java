package origins.equipment;
import java.util.Set;
import java.util.UUID;
import javax.crypto.SecretKey;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_9279;
import net.minecraft.class_9334;

/** New corrected ordinary-title marker, not an old title migration or Guardian grant. */
public final class CorrectedGearTitle {
    public static final String TAG="origins_corrected_gear_title";
    public static final String PLAIN="plain",VISUAL="complete_visual";
    private static final Set<String> FIELDS=Set.of("schema","stage","geometry","packset","catalog","appearance");
    private CorrectedGearTitle(){}
    private static class_2487 root(class_1799 stack){if(stack==null||stack.method_7960())return null;var d=stack.method_57824(class_9334.field_49628);return d==null?null:d.method_57461();}
    private static boolean visual(class_2487 root){
        if(!root.method_10573("origins_visual_review",10))return false;var v=root.method_10562("origins_visual_review");
        return v.method_10541().equals(Set.of("profile","resource_sha256","data_sha256"))&&Stage33BasicVisualStackFactory.COMPLETE_PROFILE.equals(v.method_10558("profile"))&&Stage33BasicVisualStackFactory.COMPLETE_RESOURCE.equals(v.method_10558("resource_sha256"))&&Stage33BasicVisualStackFactory.COMPLETE_DATA.equals(v.method_10558("data_sha256"));
    }
    static class_1799 markOrdinary(class_1799 old,String appearance){
        var id=Stage33GearSlotProjection.identity(old);var n=root(old);
        if(id==null||id.family()!=null||n==null||n.method_10541().contains(TAG)||!Set.of(PLAIN,VISUAL).contains(appearance)||VISUAL.equals(appearance)!=visual(n)||PLAIN.equals(appearance)&&n.method_10541().contains("origins_visual_review"))return null;
        var m=new class_2487();m.method_10569("schema",1);m.method_10582("stage",CorrectedGearScope.STAGE);m.method_10582("geometry",CorrectedGearScope.GEOMETRY);m.method_10582("packset",CorrectedGearScope.PACKSET);m.method_10582("catalog",Stage33BasicNativeGear.INDEX);m.method_10582("appearance",appearance);n.method_10566(TAG,m);
        var c=old.method_7972();c.method_57379(class_9334.field_49628,class_9279.method_57456(n));return correctedOrdinary(c)&&id.equals(Stage33GearSlotProjection.identity(c))?c:null;
    }
    public static boolean correctedOrdinary(class_1799 stack){
        var id=Stage33GearSlotProjection.identity(stack);var n=root(stack);if(id==null||id.family()!=null||n==null||!n.method_10573(TAG,10))return false;var m=n.method_10562(TAG);
        if(!m.method_10541().equals(FIELDS)||!m.method_10573("schema",3)||m.method_10550("schema")!=1)return false;
        for(String k:ListFields.TEXT)if(!m.method_10573(k,8))return false;
        String a=m.method_10558("appearance");
        return CorrectedGearScope.STAGE.equals(m.method_10558("stage"))&&CorrectedGearScope.GEOMETRY.equals(m.method_10558("geometry"))&&CorrectedGearScope.PACKSET.equals(m.method_10558("packset"))&&Stage33BasicNativeGear.INDEX.equals(m.method_10558("catalog"))&&(VISUAL.equals(a)&&visual(n)||PLAIN.equals(a)&&!n.method_10541().contains("origins_visual_review"));
    }
    /** Corrected signatures are separate newly marked native titles, never old ordinary aliases. */
    public static boolean correctedAny(class_1799 stack){return correctedOrdinary(stack)||CorrectedSignatureTitle.valid(stack);}
    private static final class ListFields{static final Set<String> TEXT=Set.of("stage","geometry","packset","catalog","appearance");}
    /** Only a structural candidate; the independent corrected title/role proof is still mandatory.
     * Historic role mask is not widened. Guardian weapons/shields require an independent role and title approval. */
    public static boolean universalGuardianCandidate(class_1799 stack){
        if(!correctedOrdinary(stack))return false;var n=root(stack).method_10562("origins_basic_equipment");var id=Stage33GearSlotProjection.identity(stack);
        return n.method_10550("role_mask")==31&&Set.of("head","chest","legs","feet","ring","necklace","relic").contains(id.kind());
    }
    /** Candidate historical mask1 club/shield, not Guardian permission. Exact corrected catalog proof separately required. */
    public static boolean historicalWarriorHandCandidate(class_1799 stack){
        if(!correctedOrdinary(stack))return false;var n=root(stack).method_10562("origins_basic_equipment");var id=Stage33GearSlotProjection.identity(stack);
        return n.method_10550("role_mask")==1&&Set.of("weapon","shield").contains(id.kind());
    }
    static class_1799 reconstructPlain(Stage33BasicNativeGear.Index book,String item,UUID owner,UUID serial,int grade,long epoch,SecretKey quality){return markOrdinary(Stage33BasicNativeGear.detached(book,item,owner,serial,grade,epoch,quality),PLAIN);}
    static class_1799 reconstructVisual(Stage33BasicNativeGear.Index book,Stage33BasicVisualStackFactory.Seat seat,String item,UUID owner,UUID serial,int grade,long epoch,SecretKey quality){return seat==null?null:markOrdinary(seat.expected(book,item,owner,serial,grade,epoch,quality),VISUAL);}
    public static String appearance(class_1799 stack){return correctedOrdinary(stack)?root(stack).method_10562(TAG).method_10558("appearance"):null;}
}
