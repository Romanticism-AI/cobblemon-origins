package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import com.google.gson.*;
import static origins.partybond.root.Stage33ClassTalentPlanner.*;

/** Exhaustive detached legal point configurations against both exact tree
 * pins. Independent matrix oracle, no controller, player or runtime mounted. */
final class CorrectedSixClassTalentMatrixTest {
    private static long checks;
    private static void ok(boolean value){if(!value)throw new AssertionError("six-role talent matrix check "+checks);checks++;}
    private static final List<String> ROLES=List.of("Warrior","Rogue","Hunter","Mage","Priest","Guardian");
    private static final Map<Integer,Integer> REQUIRE=Map.of(3,2,5,4,6,5,8,7,9,8);
    private static boolean legal(List<Integer> v,int level){
        int used=0;
        for(int i=0;i<v.size();i++)if(v.get(i)!=0){
            used++;int lv=i+2;if(lv>level||REQUIRE.containsKey(lv)&&v.get(REQUIRE.get(lv)-2)==0)return false;
        }
        return used<=level-1;
    }
    private static List<Integer> vector(int code){
        var v=new ArrayList<Integer>();for(int i=0;i<9;i++){v.add(code%3);code/=3;}return List.copyOf(v);
    }
    private static void choiceMap(JsonArray tree,List<Stage33ClassTalentPlanner.Node> catalog){
        ok(tree.size()==6);
        for(int r=0;r<6;r++){
            var role=tree.get(r).getAsJsonObject();ok(ROLES.get(r).equals(role.get("role").getAsString()));var nodes=role.getAsJsonArray("nodes");ok(nodes.size()==9);
            for(int i=0;i<9;i++){
                var node=nodes.get(i).getAsJsonObject();int level=i+2;
                ok(node.get("level").getAsInt()==level);
                var requires=node.get("requires");
                ok(Objects.equals(requires.isJsonNull()?null:requires.getAsInt(),REQUIRE.get(level)));
                var options=node.getAsJsonArray("options");ok(options.size()==2);
                if(r>=5)continue;
                for(int b=0;b<2;b++){
                    int index=r*18+i*2+b;var nativeNode=catalog.get(index);
                    ok(nativeNode.role()==r+1&&nativeNode.level()==level&&nativeNode.branch()==b+1&&nativeNode.name().equals(options.get(b).getAsJsonObject().get("name").getAsString()));
                }
            }
        }
    }
    private static Stage33GuardianTalentPlan.Plan expectedGuardian(JsonArray nodes,List<Integer> choices,NativeStage33GuardianAction.Skill skill){
        var m=new HashMap<String,Integer>();
        for(int i=0;i<9;i++)if(choices.get(i)>0){
            var option=nodes.get(i).getAsJsonObject().getAsJsonArray("options").get(choices.get(i)-1).getAsJsonObject();
            if(option.get("skill").getAsString().equalsIgnoreCase(skill.name()))m.merge(option.get("effectCode").getAsString(),option.get("magnitude").getAsInt(),Math::max);
        }
        return new Stage33GuardianTalentPlan.Plan(m.getOrDefault("first_guard_bps",0),m.getOrDefault("guard_ticks",0),m.getOrDefault("recovery_ticks",0),m.getOrDefault("lease_ticks",0));
    }
    public static void main(String[] args)throws Exception{
        byte[] oldRaw=Files.readAllBytes(Path.of(args[0])),newRaw=Files.readAllBytes(Path.of(args[1]));
        var planner=exact(oldRaw);Stage33GuardianTalentPlan.requireTree(newRaw);
        var oldTree=JsonParser.parseString(new String(oldRaw,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonArray();
        var newTree=JsonParser.parseString(new String(newRaw,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonArray();
        for(int i=0;i<5;i++)ok(oldTree.get(i).equals(newTree.get(i)));
        choiceMap(newTree,planner.catalog());
        var guardianNodes=newTree.get(5).getAsJsonObject().getAsJsonArray("nodes");
        var all=EnumSet.allOf(Fact.class);
        int[] legalCounts=new int[10];
        for(int code=0;code<19683;code++){
            var choices=vector(code);
            for(int level=1;level<=10;level++){
                boolean legal=legal(choices,level);
                ok(validChoices(level,choices)==legal);
                for(var skill:NativeStage33GuardianAction.Skill.values()){
                    var actual=Stage33GuardianTalentPlan.project(level,choices,skill);
                    if(!legal){ok(actual==null);continue;}
                    var expected=expectedGuardian(guardianNodes,choices,skill);
                    ok(actual!=null&&actual.equals(expected)&&actual.valid());
                    var kind=switch(skill){
                        case BRACE->Stage33GuardianGuardBank.Kind.BRACE;
                        case LINE->Stage33GuardianGuardBank.Kind.LINE;
                        case LINK->Stage33GuardianGuardBank.Kind.LINK;
                        case SHELTER->Stage33GuardianGuardBank.Kind.SHELTER;
                        case CHALLENGE->null;
                    };
                    if(kind!=null){float reduced=Stage33GuardianGuardBank.reduce(100,kind,actual.first());ok(reduced>=65&&reduced<=100);}
                }
                if(legal)legalCounts[level-1]++;
            }
            // Each L10 legal vector's native base effects must be strongest
            // single eligible node per kind, with no additive branch stacking.
            if(!legal(choices,10))continue;
            for(int role=1;role<=5;role++)for(var skill:Skill.values()){
                var expected=new EnumMap<Kind,Node>(Kind.class);
                for(var n:planner.catalog())if(n.role()==role&&n.skill()==skill&&n.kind()!=Kind.HISTORICAL&&choices.get(n.level()-2)==n.branch()){
                    var prior=expected.get(n.kind());
                    if(prior==null||n.amount()>prior.amount()||n.amount()==prior.amount()&&n.level()>prior.level())expected.put(n.kind(),n);
                }
                var actual=evaluate(role,choices,skill,all);
                ok(actual.size()==expected.size()&&new HashSet<>(actual).equals(new HashSet<>(expected.values())));
            }
        }
        ok(legalCounts[0]==1&&legalCounts[1]==3&&legalCounts[9]>=512);
        ok(!validChoices(10,Arrays.asList(1,null,0,0,0,0,0,0,0)));
        ok(!validChoices(11,Collections.nCopies(9,1)));
        System.out.println("PASS all six role talent trees, exact 108 branches, legal vectors by level="+Arrays.toString(legalCounts)+", checks="+checks+"; detached only");
    }
}
