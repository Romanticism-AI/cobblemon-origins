package origins.ashford.ekans;

import java.util.HashSet;
import static origins.ashford.ekans.EkansCoilHabitat.*;

public final class EkansCoilHabitatTest {
    static int n;
    static void need(boolean ok){n++;if(!ok)throw new AssertionError("check "+n);}
    public static void main(String[] args){
        need(find(BASELINE.archive,BASELINE.region)==BASELINE);
        need(find(FLOODBENCH_V4.archive,FLOODBENCH_V4.region)==FLOODBENCH_V4);
        need(find(BASELINE.archive,FLOODBENCH_V4.region)==null);
        need(find(FLOODBENCH_V4.archive,BASELINE.region)==null);
        need(find(null,null)==null);
        need(BASELINE.course.size()==8&&BASELINE.north.size()==30&&BASELINE.south.size()==27);
        need(FLOODBENCH_V4.course.size()==11&&FLOODBENCH_V4.north.size()==55&&FLOODBENCH_V4.south.size()==50);
        for(var h:EkansCoilHabitat.values()){
            var bed=h.bed();need(h.bed(bed.x()+.5,bed.y(),bed.z()+.5));
            need(!h.contact(bed.x()+.5,bed.y(),bed.z()+.5));
            for(int i=1;i<h.course.size();i++){
                var p=h.course.get(i);
                need(h.contact(p.x()+.5,p.y(),p.z()+.5)==(i<=2));
            }
            for(var route:java.util.List.of(h.course,h.north,h.south)){
                for(int i=1;i<route.size();i++){
                    var a=route.get(i-1);var b=route.get(i);
                    need(Math.abs(a.x()-b.x())+Math.abs(a.z()-b.z())==1&&Math.abs(a.y()-b.y())<=1);
                }
            }
            need(h.north.getFirst().equals(h.course.getLast())&&h.south.getFirst().equals(h.course.getLast()));
            var overlap=new HashSet<>(h.north.subList(1,h.north.size()));
            overlap.retainAll(h.south.subList(1,h.south.size()));need(overlap.isEmpty());
        }
        var a=BASELINE.bed();var b=FLOODBENCH_V4.bed();
        need(!BASELINE.bed(b.x()+.5,b.y(),b.z()+.5));
        need(!FLOODBENCH_V4.bed(a.x()+.5,a.y(),a.z()+.5));
        for(var h:EkansCoilHabitat.values())for(var other:EkansCoilHabitat.values())if(h!=other){
            for(var p:h.course)need(!other.contact(p.x()+.5,p.y(),p.z()+.5));
        }
        System.out.println(n+" Ashford mutually exclusive geometry and two-retreat assertions passed");
    }
}
