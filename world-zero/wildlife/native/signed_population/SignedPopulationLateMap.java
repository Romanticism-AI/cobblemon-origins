package origins.population.signed;

/** Exact decoded compatibility evidence, never deployment authority. */
final class SignedPopulationLateMap {
    static final String ARCHIVE="bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c";
    private SignedPopulationLateMap(){}
    static String localPin(SignedPopulationSite site){
        if(site==null)return null;
        return switch(site){
            case RUSHWATER_F059 -> "e8b9614f9714a8f75a8277af67d76d8c9942c3bff6c72a2141bb69b24bd7c5fd fe2e60b5c1f44cf68a052e81d68bc0a1b87a1dc2e6e5e078bbb89d8bcd4dd57b";
            case FROSTPINE_F028 -> "3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f 025c671ea8286c226690caf4296a43fe523fb57a8969aaa47b70a71c42994108";
            case EMBER_F078 -> "aa06fe18b298504d4aabd978ddf9fe9c0747ad04aa2626afff55b34810c95d85 b600cb6dd9c46054936df682d9b22c7bec75d706d524428673525ad23c67ac5d";
            case ICEWASH_F008 -> "70e8ee0834e7dd4ee1f49b6f2093bb2ea8853a681d53cc0abcb03bf12b122ae9 d5c7d5dedf975e5bba51e9438ab026f1e474229db6ac5cf7962cde6d04a23bff";
            case MORAINE_STARLY_F027, REEDLOCK_WEEDLE_F062, EAST_HOLLOW_CLEFFA_F011, FROSTPINE_CHINGLING_F010, HANGINGWATER_HOOTHOOT_F013,LEEGRASS_PIDGEY_F004,SPLITWEIR_RATTATA_F006 -> null;
            case QUARRY_CHARMANDER_F065,KILNWARD_BAGON_F064,FULGAR_MACHOP_F046 -> null;
            case WHITEOUT_VANILLITE_F030 -> null;
        };
    }
}
