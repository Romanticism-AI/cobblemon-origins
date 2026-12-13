package origins;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.List;

final class Tables {
    static List<String> bundled(String name) throws IOException {
        try (var input = Tables.class.getResourceAsStream("/origins/" + name)) {
            if (input == null) throw new FileNotFoundException(name);
            return new BufferedReader(new InputStreamReader(input, StandardCharsets.UTF_8)).lines().toList();
        }
    }

    static List<String[]> rows(List<String> lines, String header) {
        if (lines.isEmpty() || !lines.getFirst().equals(header.replace(' ', '\t')))
            throw new IllegalArgumentException("Invalid header: " + header);
        int size = header.split(" ").length;
        return lines.stream().skip(1).filter(line -> !line.isBlank()).map(line -> {
            String[] fields = line.split("\t", -1);
            if (fields.length != size) throw new IllegalArgumentException("Column count: " + line);
            for (String field : fields) if (field.isBlank() || !field.equals(field.strip()))
                throw new IllegalArgumentException("Invalid field: " + line);
            return fields;
        }).toList();
    }
}
