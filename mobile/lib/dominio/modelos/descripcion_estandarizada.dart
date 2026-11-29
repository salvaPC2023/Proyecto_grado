/// Lo que devuelve la estandarización: el texto en la plantilla y las incoherencias con la OT que el
/// modelo encontró (segunda institución, 29/11/2026). Las advertencias no cambian el texto: el técnico
/// decide si corrige su descripción
class DescripcionEstandarizada {
  const DescripcionEstandarizada({required this.texto, this.advertencias = const []});

  final String texto;
  final List<String> advertencias;
}
