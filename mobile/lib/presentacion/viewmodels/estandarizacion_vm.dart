import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../dominio/modelos/descripcion_estandarizada.dart';
import '../../nucleo/di.dart';

class EstandarizacionViewModel extends Notifier<AsyncValue<DescripcionEstandarizada?>> {
  @override
  AsyncValue<DescripcionEstandarizada?> build() => const AsyncValue.data(null);

  Future<DescripcionEstandarizada?> estandarizar(String texto, {String? otId, String? pasoId}) async {
    state = const AsyncValue.loading();
    state = await AsyncValue.guard(
      () => ref.read(repositorioEstandarizacionProvider).estandarizar(texto, otId: otId, pasoId: pasoId),
    );
    return state.value;
  }

  void reiniciar() => state = const AsyncValue.data(null);
}

final estandarizacionViewModelProvider =
    NotifierProvider.autoDispose<EstandarizacionViewModel, AsyncValue<DescripcionEstandarizada?>>(EstandarizacionViewModel.new);
