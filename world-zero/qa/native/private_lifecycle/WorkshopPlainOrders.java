package origins.qa.lifecycle;
import java.util.*;
/** Exact c6cba... menu manifest's 24 paid and field actions. Menus (1/8) never create paid authority. */
final class WorkshopPlainOrders{
    record Order(int code,int realm,String realmKey,String key,int grade,boolean field){
        String command(){return "trigger owfn_input set "+code;}
    }
    static final List<Order> EXACT;
    static{
        var list=new ArrayList<Order>();
        for(int g=1;g<=3;g++){
            list.add(new Order(10+g,1,"articuno","frostiron_brace",g,false));
            list.add(new Order(20+g,2,"zapdos","stormfern_wrap",g,false));
            list.add(new Order(30+g,2,"zapdos","reedlock_poultice",g,false));
            list.add(new Order(40+g,3,"moltres","blackglass_rivet",g,false));
            list.add(new Order(50+g,3,"moltres","cistern_fitting",g,false));
            list.add(new Order(70+g,1,"articuno","frostiron_brace",g,true));
            list.add(new Order(80+g,2,"zapdos","reedlock_poultice",g,true));
            list.add(new Order(90+g,3,"moltres","cistern_fitting",g,true));
        }
        EXACT=List.copyOf(list);
    }
    static Order classify(String command){
        if(command==null||command.length()>26)return null;
        for(var order:EXACT)if(order.command().equals(command))return order;
        return null;
    }
}
