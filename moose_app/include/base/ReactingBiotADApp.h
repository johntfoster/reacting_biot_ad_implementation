#pragma once

#include "MooseApp.h"

class ReactingBiotADApp : public MooseApp
{
public:
  static InputParameters validParams();

  ReactingBiotADApp(const InputParameters & parameters);
  virtual ~ReactingBiotADApp();

  static void registerApps();
  static void registerAll(Factory & factory, ActionFactory & action_factory, Syntax & syntax);
};
