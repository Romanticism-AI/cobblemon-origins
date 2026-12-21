package origins.nativeproof.capstonereturn;

import java.nio.file.*;
import java.util.*;

final class CapstoneReturnWitnessTest {
    static final long SEALED=9_500_000_000L;
    static final Object A=new Object(),B=new Object(),CA=new Object(),CB=new Object();
    static UUID id(int n){return new UUID(0,n);}
    static void check(boolean ok,String label){if(!ok)throw new AssertionError(label);}
    static CapstoneReturnWitness.Seal bind(CapstoneReturnWitness.Route route){
        return new CapstoneReturnWitness.Seal(route,id(100),"a".repeat(32),id(1),id(2),id(3),"fixture:sealed-egg",
            List.of(id(4),id(5)),21,42,SEALED-10,SEALED,SEALED+5000);
    }
    static CapstoneReturnWitness.Tick frame(CapstoneReturnWitness.Seal s,UUID id,long t,Object p,Object c,
                                            CapstoneReturnWitness.Position q,boolean grounded,boolean dry){
        return new CapstoneReturnWitness.Tick(s,id,t,p,c,q,true,grounded,
            dry?s.route().pads.stream().filter(q::on).findFirst().orElse(null):null);
    }
    static CapstoneReturnWitness.Position point(String s){
        var v=s.split(":");
        return new CapstoneReturnWitness.Position(Integer.parseInt(v[0])+.5,Integer.parseInt(v[1]),Integer.parseInt(v[2])+.5);
    }
    static void route(CapstoneReturnWitness.Route r,List<CapstoneReturnWitness.Position> path)throws Exception{
        var s=bind(r);
        check(path.size()>60&&path.getFirst().on(r.pads.getFirst())&&path.getLast().on(r.pads.getLast()),"official route required");
        var ok=new CapstoneReturnWitness(s);
        check(ok.observe(frame(s,id(4),SEALED-1,A,CA,path.getFirst(),true,true)).isEmpty(),"pre-egg time");
        check(ok.observe(frame(s,id(6),SEALED,A,CA,path.getFirst(),true,true)).isEmpty(),"outside owner");
        int result=0;
        for(int i=0;i<path.size();i++){
            var f=frame(s,id(4),SEALED+i,A,CA,path.get(i),true,true);
            if(ok.observe(f).isPresent())result++;
            check(ok.observe(f).isEmpty(),"one capture per owner");
            if(ok.observe(frame(s,id(5),SEALED+i,B,CB,path.get(i),true,true)).isPresent())result++;
        }
        check(result==2&&ok.observations().size()==2,"independent original eligible returns");
        for(var note:ok.observations()){
            check(note.seal().equals(s)&&note.checkpointTicks().size()==r.pads.size()&&note.last()==r.pads.getLast(),
                "exact historic milestones stay bound to verified victory and seal");
            check(note.checkpointTicks().getFirst()==SEALED&&note.checkpointTicks().getLast()==SEALED+path.size()-1L,
                "original saved chronology preserved");
        }
        ok.retire();
        check(ok.observations().isEmpty(),"retired state not reused");
        var jump=new CapstoneReturnWitness(s);
        jump.observe(frame(s,id(4),SEALED,A,CA,path.getFirst(),true,true));
        jump.observe(frame(s,id(4),SEALED+1,A,CA,path.getLast(),true,true));
        check(jump.observations().isEmpty(),"teleport did not verify a return");
        var wrong=new CapstoneReturnWitness(s);
        var other=bind(r==CapstoneReturnWitness.Route.WHITEOUT?CapstoneReturnWitness.Route.THUNDERHEAD:CapstoneReturnWitness.Route.WHITEOUT);
        for(int mode=0;mode<6;mode++){
            var refused=new CapstoneReturnWitness(s);
            for(int i=0;i<path.size();i++){
                var f=frame(mode==0&&i==15?other:s,id(4),SEALED+i+(mode==1&&i>=15?1L:0L),A,
                    mode==2&&i>=15?CB:CA,path.get(i),mode!=3||i!=path.size()-1,mode!=4||i!=path.size()-1);
                if(mode==5&&i==15){refused.absent(id(4));continue;}
                check(refused.observe(f).isEmpty(),"incorrect route yielded a sample: "+mode);
            }
            check(refused.observations().isEmpty(),"kept invalid progress: "+mode);
        }
        check(wrong.observe(frame(s,id(4),200,A,CA,path.getFirst(),true,true)).isEmpty()
              &&wrong.observe(frame(s,id(4),s.expires(),A,CA,path.getFirst(),true,true)).isEmpty(),
              "restart-local clock or expired permit");
        check(CapstoneNativeReturn.reviewedCandidateOnly(false,null,null,null,null)==null,"factory default OFF");
        System.out.println(r+" "+(path.size()-1)+" real signed route edges, two independent positive and 10 refusal cases");
    }
    public static void main(String[] args)throws Exception{
        Set<CapstoneReturnWitness.Route> found=EnumSet.noneOf(CapstoneReturnWitness.Route.class);
        for(String line:Files.readAllLines(Path.of(args[0]))){
            var row=line.split("=",2);
            var r=CapstoneReturnWitness.Route.valueOf(row[0]);
            check(found.add(r),"duplicate archive route");
            route(r,Arrays.stream(row[1].split(",")).map(CapstoneReturnWitnessTest::point).toList());
        }
        var historic=EnumSet.of(CapstoneReturnWitness.Route.WHITEOUT,CapstoneReturnWitness.Route.THUNDERHEAD);
        if(args.length>1&&args[1].equals("--all"))check(found.equals(EnumSet.allOf(CapstoneReturnWitness.Route.class)),"missing archived route");
        else check(found.equals(historic)||found.equals(EnumSet.allOf(CapstoneReturnWitness.Route.class)),"missing archived route");
    }
}
