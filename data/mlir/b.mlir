// keyword rosetta control shell: mlir / b
// decoy: furniture line keeps the four files parallel
module {
  func.func private @probe_cleanup(i32) -> ()

  func.func @probe_bypass(%arg0: i32) {
    func.call @probe_cleanup(%arg0) : (i32) -> ()
    return
  }

  func.func @probe_telemetry(%arg0: i32) {
    return
  }

  func.func @probe_state(%arg0: i32) {
    return
  }
}
