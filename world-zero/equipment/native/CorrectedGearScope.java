package origins.equipment;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;

/** Exact Woodland43 corrected review scope; no Stage33/Pith aliases or production claim. */
record CorrectedGearScope(UUID owner,UUID session,UUID world,UUID deployment,UUID nonce,String stage,String geometry,String packset,String runtime,long revision,long observed,long expires){
    static final String STAGE="cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65";
    static final String GEOMETRY="60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba";
    static final String PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390";
    boolean valid(){var ids=Arrays.asList(owner,session,world,deployment,nonce);return ids.stream().allMatch(Stage33GearOperationReceipt::uuid)&&new HashSet<>(ids).size()==5&&STAGE.equals(stage)&&GEOMETRY.equals(geometry)&&PACKSET.equals(packset)&&Stage33GearOperationReceipt.hash(runtime)&&revision>0&&observed>=0&&expires>=observed&&expires-observed<=80;}
    boolean deployment(CorrectedNativeOwnerFence.Scope s){return valid()&&s!=null&&s.valid()&&world.equals(s.world())&&deployment.equals(s.deployment())&&stage.equals(s.stage())&&geometry.equals(s.geometry())&&packset.equals(s.packset())&&runtime.equals(s.runtime());}
    boolean matches(CorrectedOwnerPermit.Plan p,String lane,String intent){return valid()&&p!=null&&stage.equals(p.stage())&&geometry.equals(p.geometry())&&packset.equals(p.packset())&&world.equals(p.world())&&deployment.equals(p.deployment())&&owner.equals(p.owner())&&session.equals(p.session())&&nonce.equals(p.nonce())&&lane.equals(p.lane())&&revision==p.revision()&&observed==p.observed()&&expires==p.expires()&&intent.equals(p.intent());}
    boolean sameOwnerDeployment(CorrectedGearScope s){return valid()&&s!=null&&s.valid()&&owner.equals(s.owner)&&world.equals(s.world)&&deployment.equals(s.deployment)&&stage.equals(s.stage)&&geometry.equals(s.geometry)&&packset.equals(s.packset)&&runtime.equals(s.runtime);}
    Map<String,Object> fields(){var m=new TreeMap<String,Object>();m.put("owner",owner.toString());m.put("session",session.toString());m.put("world",world.toString());m.put("deployment",deployment.toString());m.put("nonce",nonce.toString());m.put("stage",stage);m.put("geometry",geometry);m.put("packset",packset);m.put("runtime",runtime);m.put("revision",revision);m.put("observed",observed);m.put("expires",expires);return m;}
    static final Codec<CorrectedGearScope> CODEC=RecordCodecBuilder.<CorrectedGearScope>create(x->x.group(
        Stage33GearOperationReceipt.UUID_CODEC.fieldOf("owner").forGetter(CorrectedGearScope::owner),Stage33GearOperationReceipt.UUID_CODEC.fieldOf("session").forGetter(CorrectedGearScope::session),Stage33GearOperationReceipt.UUID_CODEC.fieldOf("world").forGetter(CorrectedGearScope::world),Stage33GearOperationReceipt.UUID_CODEC.fieldOf("deployment").forGetter(CorrectedGearScope::deployment),Stage33GearOperationReceipt.UUID_CODEC.fieldOf("nonce").forGetter(CorrectedGearScope::nonce),Codec.STRING.fieldOf("stage").forGetter(CorrectedGearScope::stage),Codec.STRING.fieldOf("geometry").forGetter(CorrectedGearScope::geometry),Codec.STRING.fieldOf("packset").forGetter(CorrectedGearScope::packset),Codec.STRING.fieldOf("runtime").forGetter(CorrectedGearScope::runtime),Codec.LONG.fieldOf("revision").forGetter(CorrectedGearScope::revision),Codec.LONG.fieldOf("observed").forGetter(CorrectedGearScope::observed),Codec.LONG.fieldOf("expires").forGetter(CorrectedGearScope::expires)).apply(x,CorrectedGearScope::new)).validate(s->s.valid()?DataResult.success(s):DataResult.error(()->"invalid corrected Woodland gear scope"));
}
