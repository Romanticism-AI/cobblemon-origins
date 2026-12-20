package origins.partybond.root;
import java.io.ByteArrayInputStream;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import net.fabricmc.api.EnvType;
import net.fabricmc.loader.impl.discovery.ModCandidateImpl;
import net.fabricmc.loader.impl.discovery.ModResolver;
import net.fabricmc.loader.impl.discovery.ModResolutionException;
import net.fabricmc.loader.impl.metadata.DependencyOverrides;
import net.fabricmc.loader.impl.metadata.LoaderModMetadata;
import net.fabricmc.loader.impl.metadata.ModMetadataParser;
import net.fabricmc.loader.impl.metadata.VersionOverrides;

/** Real Fabric metadata + SAT resolver, with synthetic dependency metadata; does not launch mods or discover client/server. */
public final class PrivatePracticeMountExclusionTest {
    private static final List<String> PRACTICES=List.of("warrior","priest","mage","hunter_aim","rogue");
    private static final List<String> IDS=List.of("origins_warrior_guard_trigger_review","origins_priest_aid_trigger_review",
        "origins_mage_focus_trigger_review","origins_hunter_aim_trigger_review","origins_rogue_sidestep_trigger_review");
    private static final VersionOverrides VO=new VersionOverrides();
    private static DependencyOverrides dependencyOverrides;
    private static Method plain;
    private static ModCandidateImpl candidate(String label,String json)throws Exception{
        var meta=ModMetadataParser.parseMetadata(new ByteArrayInputStream(json.getBytes(StandardCharsets.UTF_8)),
            label,List.of(),VO,dependencyOverrides,false);
        return (ModCandidateImpl)plain.invoke(null,List.of(Path.of(label)),meta,false,List.of());
    }
    private static ModCandidateImpl builtin(String id,String version)throws Exception{
        return candidate(id,"{\"schemaVersion\":1,\"id\":\""+id+"\",\"version\":\""+version+"\"}");
    }
    private static List<ModCandidateImpl> deps()throws Exception{
        return new ArrayList<>(List.of(builtin("minecraft","1.21.1"),builtin("fabric-api","0.116.19+1.21.1"),
            builtin("fabricloader","0.20.1"),builtin("cobblemon","1.8.4+1.21.1")));
    }
    private static void expectedAccepted(List<ModCandidateImpl> mods,int n)throws Exception{
        var resolved=ModResolver.resolve(mods,EnvType.SERVER,Map.of());
        if(resolved.size()!=n)throw new AssertionError("resolved "+resolved.size()+", wanted "+n);
    }
    private static void rejectAllPairs(List<String> labels,List<String> locked,List<String> controls)throws Exception{
        int count=0;
        for(int i=0;i<locked.size();i++){
            var one=deps();
            var isolated=candidate(labels.get(i),locked.get(i));
            if(!isolated.getId().equals(IDS.get(i)))throw new AssertionError("unexpected practice identity");
            var exact=new java.util.HashSet<>(IDS);exact.remove(isolated.getId());
            for(var req:isolated.getMetadata().getDependencies()){
                if(req.getKind()!=net.fabricmc.loader.api.metadata.ModDependency.Kind.BREAKS)continue;
                if(!exact.remove(req.getModId())||!req.matches(net.fabricmc.loader.api.Version.parse("0.0.1"))
                    ||!req.matches(net.fabricmc.loader.api.Version.parse("9999.9999.9999")))
                    throw new AssertionError("missing unconditional mutual exclusion: "+req);
            }
            if(!exact.isEmpty())throw new AssertionError("one-sided exclusions missing: "+exact);
            one.add(isolated);expectedAccepted(one,5);
            for(int j=i+1;j<locked.size();j++){
                var pair=deps();var a=candidate(labels.get(i),locked.get(i));var b=candidate(labels.get(j),locked.get(j));
                pair.add(a);pair.add(b);
                try{ModResolver.resolve(pair,EnvType.SERVER,Map.of());throw new AssertionError("Accepted "+a.getId()+" + "+b.getId());}
                catch(ModResolutionException expected){
                    var m=String.valueOf(expected.getMessage());
                    if(!m.contains(a.getId())||!m.contains(b.getId()))throw new AssertionError(m,expected);
                }
                var before=deps();before.add(candidate(labels.get(i),controls.get(i)));before.add(candidate(labels.get(j),controls.get(j)));
                expectedAccepted(before,6);count++;
            }
        }
        if(count!=10)throw new AssertionError("Expected ten distinct optional pair controls");
        System.out.println("PASS Fabric Loader 0.20.1 metadata/SAT: 5 permitted single mounts, 10 forbidden pairs, 10 permissive weakened controls");
    }
    public static void verify(List<String> locked,Path configDirectory)throws Exception{
        plain=ModCandidateImpl.class.getDeclaredMethod("createPlain",List.class,LoaderModMetadata.class,boolean.class,Collection.class);
        plain.setAccessible(true);
        dependencyOverrides=new DependencyOverrides(configDirectory);
        if(locked.size()!=PRACTICES.size())throw new AssertionError("Need five exact practice descriptors");
        var controls=new ArrayList<String>();
        for(int i=0;i<locked.size();i++){
            var raw=locked.get(i);var n=PRACTICES.get(i);
            var profile=raw.replaceFirst(",\\s*\"breaks\"\\s*:\\s*\\{[^}]*}","");
            if(profile.equals(raw))throw new AssertionError("breaks absent on "+n);
            controls.add(profile);
        }
        rejectAllPairs(PRACTICES,locked,controls);
    }
    public static void main(String[] args)throws Exception{
        var root=Path.of(args.length>0?args[0]:"world-zero/wildlife/bond/native_damage/staging");
        var locked=new ArrayList<String>();
        for(var n:PRACTICES)locked.add(Files.readString(root.resolve(n).resolve("fabric.mod.json")));
        verify(locked,root.resolve("resolver-test-no-overrides"));
    }
}
