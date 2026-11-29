import '../modelos/descripcion_estandarizada.dart';

abstract interface class RepositorioEstandarizacion {
  /// Con [otId] y [pasoId] el modelo recibe el contexto de la OT y revisa la coherencia de la descripción
  Future<DescripcionEstandarizada> estandarizar(String texto, {String? otId, String? pasoId});
}
