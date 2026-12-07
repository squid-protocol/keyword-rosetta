// keyword rosetta control shell: mlir / main
// Author: keyword-rosetta generator
// decoy: furniture line keeps the four files parallel
module {
  func.func private @probe_globals(i32) -> ()

  // Entry: dispatches the probes held in this file.
  func.func @dispatch(%arg0: i32) {
    // Graph Decoy: this comment cluster contains a fake function call.
    // func.call @phantom_decoy_call(%arg0) : (i32) -> ()
    func.call @probe_branch(%arg0) : (i32) -> ()
    func.call @probe_io(%arg0) : (i32) -> ()
    func.call @probe_risk(%arg0) : (i32) -> ()
    func.call @probe_globals(%arg0) : (i32) -> ()
    return
  }

  func.func @probe_branch(%arg0: i32) {
    return
  }

  func.func @probe_io(%arg0: i32) {
    "rosetta.note"() {text = "call @phantom_decoy_call"} : () -> ()
    return
  }

  func.func @probe_risk(%arg0: i32) {
    %HACK_LEVEL = arith.addi %arg0, %arg0 : i32
    return
  }
}
