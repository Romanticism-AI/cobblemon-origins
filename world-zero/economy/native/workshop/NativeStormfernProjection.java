package origins.workshop;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_2509;
import net.minecraft.class_2522;
import net.minecraft.class_7225;
/** Detached final-scope native Stormfern exact projection. No live slot, XP or wear writer. */
final class NativeStormfernProjection{
 record Plan(NativeStormfernObserver.Hit hit,NativeStormfernObserver.Site alias,int grade,int selected,int output,long beforeDue,long afterDue,int wearBefore,int wearAfter,String toolDigest,List<WorkshopNativeProjection.Cell> before,List<WorkshopNativeProjection.Cell> after){Plan{before=Collections.unmodifiableList(new ArrayList<>(before));after=Collections.unmodifiableList(new ArrayList<>(after));}}
 static String commodityText(int q){if(q<1||q>3)throw new IllegalArgumentException("grade");return "{components:{\"minecraft:custom_data\":{origins_realm_harvest:{gather:1b,quality:"+q+",realm:2}},\"minecraft:custom_model_data\":423231,\"minecraft:custom_name\":'\"Stormfern Fiber Q"+q+"\"'},count:1,id:\"minecraft:string\"}";}
 static boolean valid(Plan p){if(p==null||p.hit==null||p.alias==null)return false;var h=p.hit;var a=p.alias;return h.stage().equals(NativeStormfernObserver.GEOMETRY)&&h.alias().equals(a.alias)&&h.site().equals(a.pool)&&h.sourceSha().equals(a.source)&&h.origin()==a.origin&&h.leaveCount()>=0&&(h.origin()!=1||h.leaveCount()==0)&&WorkshopNativeProjection.uuid(h.owner())&&WorkshopNativeProjection.uuid(h.world())&&WorkshopNativeProjection.uuid(h.session())&&WorkshopNativeProjection.uuid(h.serial())&&WorkshopNativeProjection.uuid(h.marker())&&h.event().equals(NativeStormfernObserver.event(h.owner(),h.marker(),a,h.tick()))&&p.grade>=1&&p.grade<=3&&p.selected>=0&&p.selected<9&&p.output>=0&&p.output<36&&p.beforeDue>=0&&h.tick()>=p.beforeDue&&h.tick()<=Long.MAX_VALUE-500&&p.afterDue==h.tick()+500&&p.wearBefore>=3&&p.wearBefore<=12&&p.wearAfter==p.wearBefore-3&&WorkshopNativeProjection.hash(p.toolDigest)&&p.before.size()==41&&p.after.size()==41;}
 static class_1799[] project(Plan p,class_1799[] original,class_7225.class_7874 reg){if(!valid(p)||original==null||original.length!=41||!p.before.equals(WorkshopNativeProjection.read(original,reg))||!FieldUseNativeProjection.mainTool(original[p.selected],reg,"stormfern_wrap",p.toolDigest))return null;int first=-1;for(int i=0;i<36;i++)if(p.before.get(i)==null){first=i;break;}if(first!=p.output)return null;
  try{var next=original.clone();next[first]=class_1799.field_24671.parse(reg.method_57093(class_2509.field_11560),class_2522.method_10718(commodityText(p.grade))).getOrThrow();return p.after.equals(WorkshopNativeProjection.read(next,reg))?next:null;}catch(Exception|LinkageError refusal){return null;}
 }
 private NativeStormfernProjection(){}
}
