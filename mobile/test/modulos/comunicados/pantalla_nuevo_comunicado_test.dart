import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:maintenance_app/presentacion/pantallas/comunicados/pantalla_nuevo_comunicado.dart';
import 'package:maintenance_app/presentacion/pantallas/ordenes_trabajo/formato_ot.dart';

import '../../compartido/app_de_prueba.dart';
import '../acceso_roles/repositorios_falsos.dart';

void main() {
  testWidgets('por defecto el comunicado vence al final del día siguiente', (tester) async {
    await montarPantalla(tester, const PantallaNuevoComunicado(personal: false), sesion: perfilSupervisor);

    final manana = DateUtils.dateOnly(DateTime.now()).add(const Duration(days: 1));
    expect(find.text(formatoFecha(manana)), findsOneWidget);
  });
}
