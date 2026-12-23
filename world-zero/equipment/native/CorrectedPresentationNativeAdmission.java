package origins.equipment;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.CorrectedUnifiedProfileSource;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Actual plain native HUD admission, exact same unified profile as combat.
 * No unreviewed resource pack endpoint or fabricated resource values. Native
 * resource HUD is read by the presentation unit from its actual combat owner. */
public final class CorrectedPresentationNativeAdmission implements CorrectedPresentationCompositionUnit.Admission {
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedUnifiedProfileSource profiles;
 private CorrectedPresentationNativeAdmission(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,CorrectedUnifiedProfileSource p){server=s;world=w;fence=f;code=c;profiles=p;}
 public static CorrectedPresentationNativeAdmission candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,CorrectedUnifiedProfileSource profiles){if(!requested||s==null||w==null||f==null||code==null||profiles==null||!s.method_18854()||s.method_3788()!=0||!f.accepts(s,f.scope())||!code.matchesActualClassOrigin(CorrectedPresentationNativeAdmission.class)||!code.matchesActualClassOrigin(CorrectedHudPacketArbiter.class)||!code.matchesActualClassOrigin(CorrectedUnifiedProfileSource.class))return null;return new CorrectedPresentationNativeAdmission(s,w,f,code,profiles);}
 public boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,String adapter,CorrectedPresentationCompositionUnit.Offer optional){return s==server&&w==world&&scope.equals(fence.scope())&&fence.accepts(s,scope)&&optional==null&&code.fields().get("adapterPins") instanceof java.util.Map<?,?> m&&adapter!=null&&adapter.equals(m.get("PRESENTATION"));}
 public boolean exactReviewedPackEndpoint(CorrectedNativeOwnerFence.Scope scope,CorrectedPresentationCompositionUnit.Offer optional){return fence.scope().equals(scope)&&optional==null;}
 public CorrectedPresentationCompositionUnit.ProfileContext currentProfile(class_3218 w,class_3222 p,long now){if(w!=world||p==null||now!=world.method_8510()||!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,w,p)||fence.frozen(p.method_5667()))return null;var q=profiles.current(w,p,server.method_3780());return q==null?null:new CorrectedPresentationCompositionUnit.ProfileContext(q.nativeProfile(),p.method_45163(),q.admittedSession(),q.life(),q.combatProfile(),q.room());}
 public CorrectedPresentationCompositionUnit.SignedHud currentHud(class_3218 w,class_3222 p,long now){return null;} // actual resource owner is read independently by presentation unit
 public boolean presentationQuiet(class_3218 w,class_3222 p,long now){return w==world&&p!=null&&world.method_8510()==now&&CorrectedWoodlandRuntimeOperator.authenticatedNative(server,w,p)&&!fence.frozen(p.method_5667());}
 public void actualPackStatus(CorrectedPresentationCompositionUnit.Status status){throw new IllegalStateException("plain only: no pack was offered");}
 public void joined(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token token){if(s!=server||!token.current(s,fence.scope())||!CorrectedWoodlandRuntimeOperator.authenticatedNative(s,world,p))throw new IllegalStateException("actual presentation actor refused");}
 public void left(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token token){}
}
