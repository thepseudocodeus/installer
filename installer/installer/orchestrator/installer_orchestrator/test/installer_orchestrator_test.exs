defmodule InstallerOrchestratorTest do
  use ExUnit.Case
  doctest InstallerOrchestrator

  test "greets the world" do
    assert InstallerOrchestrator.hello() == :world
  end
end
