#include "MooseMain.h"
#include "ReactingBiotADApp.h"

int
main(int argc, char * argv[])
{
  return Moose::main<ReactingBiotADApp>(argc, argv);
}
