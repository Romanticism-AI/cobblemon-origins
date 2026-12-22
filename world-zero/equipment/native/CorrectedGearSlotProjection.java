package origins.equipment;
import java.util.List;
import net.minecraft.class_1799;
import net.minecraft.class_7225;
/** Corrected-stage exact current title authority and unchanged native identity/fingerprint. */
final class CorrectedGearSlotProjection{
 static final String ATTACHMENT=CorrectedGearSavedProjection.VIRTUAL;
 static List<Stage33GearSlotProjection.View> view(Stage33GearSlotProjection.Snapshot s,Stage33GearSlotProjection.Authority titles){return Stage33GearSlotProjection.viewCorrected(s,titles);}
 static Stage33GearSlotProjection.Snapshot move(Stage33GearSlotProjection.Snapshot s,Stage33GearSlotProjection.Slot slot,int bag,boolean equip,Stage33GearSlotProjection.Authority titles){return Stage33GearSlotProjection.moveCorrected(s,slot,bag,equip,titles);}
 static String fingerprint(class_1799 item,class_7225.class_7874 lookup){return Stage33GearOperationReceipt.itemDigest(item,lookup);}
 private CorrectedGearSlotProjection(){}
}
