#include "ReactingBiotADApp.h"

#include "AppFactory.h"
#include "Moose.h"
#include "MooseSyntax.h"
#include "SolidMechanicsApp.h"

InputParameters
ReactingBiotADApp::validParams()
{
  InputParameters params = MooseApp::validParams();
  params.set<bool>("use_legacy_material_output") = false;
  params.set<bool>("use_legacy_initial_residual_evaluation_behavior") = false;
  return params;
}

registerKnownLabel("ReactingBiotADApp");
registerKnownLabel("MulticomponentReactiveFlowApp");

ReactingBiotADApp::ReactingBiotADApp(const InputParameters & parameters) : MooseApp(parameters)
{
  ReactingBiotADApp::registerAll(_factory, _action_factory, _syntax);
}

ReactingBiotADApp::~ReactingBiotADApp() {}

void
ReactingBiotADApp::registerAll(Factory & factory,
                               ActionFactory & action_factory,
                               Syntax & syntax)
{
  SolidMechanicsApp::registerAll(factory, action_factory, syntax);
  Registry::registerObjectsTo(factory, {"ReactingBiotADApp", "MulticomponentReactiveFlowApp"});
}

void
ReactingBiotADApp::registerApps()
{
  registerApp(ReactingBiotADApp);
}

extern "C" void
ReactingBiotADApp__registerAll(Factory & factory, ActionFactory & action_factory, Syntax & syntax)
{
  ReactingBiotADApp::registerAll(factory, action_factory, syntax);
}

extern "C" void
ReactingBiotADApp__registerApps()
{
  ReactingBiotADApp::registerApps();
}
