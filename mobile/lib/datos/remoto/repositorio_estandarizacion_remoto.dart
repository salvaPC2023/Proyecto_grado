import 'package:dio/dio.dart';

import '../../dominio/modelos/descripcion_estandarizada.dart';
import '../../dominio/repositorios/repositorio_estandarizacion.dart';
import 'traducir_errores.dart';

class RepositorioEstandarizacionRemoto implements RepositorioEstandarizacion {
  RepositorioEstandarizacionRemoto(this._dio);
  final Dio _dio;

  @override
  Future<DescripcionEstandarizada> estandarizar(String texto, {String? otId, String? pasoId}) {
    return traducirErrores(() async {
      final respuesta = await _dio.post('/descripciones/estandarizar', data: {
        'texto': texto,
        'ot_id': ?otId,
        'paso_id': ?pasoId,
      });
      return DescripcionEstandarizada(
        texto: respuesta.data['texto_estandarizado'] as String,
        advertencias: ((respuesta.data['advertencias'] as List?) ?? const []).cast<String>(),
      );
    });
  }
}
