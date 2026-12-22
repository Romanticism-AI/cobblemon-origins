package origins.nativeproof;

import java.nio.file.*;
import java.util.*;
final class Stage33SurveyProgressWitnessTest {
    static int n;
    static void need(boolean b,String why){n++;if(!b)throw new AssertionError(why);}
    static Map<String,Integer> scores(Stage33SurveyProgressWitness.Site site,int stage,int role,int size,int nonce,int level){
        var s=new HashMap<String,Integer>();
        for(String k:List.of("ocs_nonce","ocs_seen","ocs_group","ocs_bg"))s.put(k,nonce);
        for(String k:List.of("ocs_size","ocs_bz"))s.put(k,size);
        for(String k:List.of("ocs_role","ocs_br"))s.put(k,role);
        for(String k:List.of("ocs_site","ocs_bs"))s.put(k,site.code());
        for(String k:List.of("ocs_bw","owz_realm","owpa_home"))s.put(k,site.realm());
        for(String k:List.of("owzp_lv","ocs_level"))s.put(k,level);
        s.put("owpa_slot1",1);s.put("owzp_class",4);s.put("owz_entry_safe",0);s.put("owca_death",0);s.put("ocs_dm",0);s.put("ocs_deaths",0);
        s.put("ocs_stage",stage);s.put("ocs_min",site.minimum());s.put("ocs_exp",900);s.put("ocs_exit",0);
        s.put(site.puzzle().done(),nonce);
        if(site.puzzle().stamp()!=null){s.put(site.puzzle().stamp(),2);s.put(site.puzzle().leave(),2);}
        return s;
    }
    static Stage33SurveyProgressWitness.Tick tick(Stage33SurveyProgressWitness.Site site,List<Stage33ReturnPathWitness.Session> sessions,
            long t,int stage,int at,boolean exact,boolean gate,String altered){
        var a=site.stations().get(at);var seats=new ArrayList<Stage33SurveyProgressWitness.Seat>();
        for(int i=0;i<sessions.size();i++){
            var s=scores(site,stage,i+1,sessions.size(),5,site.minimum());
            if(altered!=null&&i==sessions.size()-1)s.remove(altered);
            seats.add(new Stage33SurveyProgressWitness.Seat(sessions.get(i),new Stage33ReturnPathWitness.Position(a.x()+.5+i*.4,a.y(),a.z()+.5),true,true,s));
        }
        return new Stage33SurveyProgressWitness.Tick(t,seats,gate?new HashSet<>(site.puzzle().armed()):Set.of(),exact);
    }
    static long walk(Stage33SurveyProgressWitness machine,Stage33SurveyProgressWitness.Site site,List<Stage33ReturnPathWitness.Session> sessions,
            long time,int stage){
        if(stage==0)return time;
        var from=site.stations().get(stage-1);var to=site.stations().get(stage);
        int steps=(int)Math.ceil(Math.max(Math.hypot(to.x()-from.x(),to.z()-from.z()),Math.abs(to.y()-from.y()))/.9);
        for(int j=1;j<=steps;j++){
            double f=(double)j/steps;var seats=new ArrayList<Stage33SurveyProgressWitness.Seat>();
            for(int i=0;i<sessions.size();i++)seats.add(new Stage33SurveyProgressWitness.Seat(sessions.get(i),
                new Stage33ReturnPathWitness.Position(from.x()+.5+i*.4+(to.x()-from.x())*f,from.y()+(to.y()-from.y())*f,
                    from.z()+.5+(to.z()-from.z())*f),true,true,scores(site,stage,i+1,sessions.size(),5,site.minimum())));
            need(machine.observe(new Stage33SurveyProgressWitness.Tick(time++,seats,new HashSet<>(site.puzzle().armed()),j==steps)).isEmpty(),"no skipped stage during synthetic motion");
        }
        return time;
    }
    public static void main(String[] args)throws Exception{
        byte[] raw=Files.readAllBytes(Path.of(args[0]));var catalog=Stage33SurveyProgressWitness.catalog(raw);
        need(catalog.size()==9&&catalog.values().stream().mapToInt(s->s.stations().size()).sum()==36,"all exact station anchors");
        var world=new Object();var a=new Stage33ReturnPathWitness.Session(new Object(),new Object(),new Object(),world,0);
        var b=new Stage33ReturnPathWitness.Session(new Object(),new Object(),new Object(),world,0);
        for(var site:catalog.values())for(int size:new int[]{1,2}){
            var sessions=size==1?List.of(a):List.of(a,b);
            if(size==1&&site.minimum()==10){
                try{new Stage33SurveyProgressWitness(site,sessions,5,900);throw new AssertionError("solo capstone accepted");}catch(IllegalArgumentException expected){n++;}
                continue;
            }
            var m=new Stage33SurveyProgressWitness(site,sessions,5,900);long time=100;
            for(int phase=0;phase<4;phase++){
                time=walk(m,site,sessions,time,phase);
                need(m.observe(tick(site,sessions,time++,phase,phase,true,true,null)).isEmpty(),"no transition on same stage");
                var q=m.observe(tick(site,sessions,time,phase+1,phase,true,true,null)).orElseThrow();
                need(q.phase().equals(Stage33SurveyProgressWitness.PHASES.get(phase))&&q.observed()==time++&&
                    q.activeRole()==(size==2&&phase==2?2:1),"exact ordered original role");
            }
            need(m.observe(tick(site,sessions,time,4,3,true,true,null)).isEmpty(),"no replay/extra stage");
            for(String kind:List.of("missing-gate","missing-done","missing-station","wrong-role","skip-stage","skip-tick","foreign-session","teleport","wet")){
                m=new Stage33SurveyProgressWitness(site,sessions,5,900);time=100;
                int bad=Stage33SurveyProgressWitness.PHASES.indexOf(site.puzzle().phase());
                for(int phase=0;phase<bad;phase++){
                    time=walk(m,site,sessions,time,phase);m.observe(tick(site,sessions,time++,phase,phase,true,true,null));
                    need(m.observe(tick(site,sessions,time++,phase+1,phase,true,true,null)).isPresent(),"earlier accepted phases unchanged");
                }
                time=walk(m,site,sessions,time,bad);m.observe(tick(site,sessions,time++,bad,bad,true,true,null));
                var other=kind.equals("foreign-session")?(size==2?List.of(a,new Stage33ReturnPathWitness.Session(new Object(),new Object(),new Object(),world,0)):
                   List.of(new Stage33ReturnPathWitness.Session(new Object(),new Object(),new Object(),world,0))):sessions;
                var changed=kind.equals("missing-done")?site.puzzle().done():kind.equals("wrong-role")?"ocs_role":null;
                var t=tick(site,other,time+(kind.equals("skip-tick")?1:0),bad+1+(kind.equals("skip-stage")?1:0),bad,
                        !kind.equals("missing-station"),!kind.equals("missing-gate"),changed);
                if(kind.equals("teleport")||kind.equals("wet")){
                    var moved=new ArrayList<>(t.seats());var old=moved.getLast();var pos=old.position();
                    if(kind.equals("teleport"))pos=new Stage33ReturnPathWitness.Position(pos.x()+2,pos.y(),pos.z());
                    moved.set(moved.size()-1,new Stage33SurveyProgressWitness.Seat(old.session(),pos,old.grounded(),!kind.equals("wet"),old.scores()));
                    t=new Stage33SurveyProgressWitness.Tick(t.saved(),moved,t.armed(),t.stationExact());
                }
                need(m.observe(t).isEmpty(),"refuse "+kind+" "+site.name());
            }
        }
        var bad=raw.clone();bad[0]=' ';try{Stage33SurveyProgressWitness.catalog(bad);throw new AssertionError("wrong catalog");}catch(java.io.IOException expected){n++;}
        Path tmp=Files.createTempDirectory("origins-survey-offline-");
        need(Stage33SurveyProgressWitness.reviewPhysicalPackset(tmp).isEmpty(),"empty candidate cannot qualify");
        for(int i=0;i<43;i++)Files.writeString(tmp.resolve("fake"+i+".zip"),"synthetic");
        need(Stage33SurveyProgressWitness.reviewPhysicalPackset(tmp).isEmpty(),"count alone cannot qualify");
        try(var files=Files.list(tmp)){for(var f:files.toList())Files.delete(f);}Files.delete(tmp);
        need(Stage33SurveyProgressWitness.Native.openReviewed(false,null,null,null,null,null,0,0,null,null).isEmpty(),"no native approval or mount");
        System.out.println("Stage33 survey candidate "+n+" pure ordered original role and exact anchor cases PASS; no actual native observer invoked");
    }
}
