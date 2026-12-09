// keyword rosetta control shell: mlir / a
// decoy: furniture line keeps the four files parallel
module {
  func.func private @probe_bypass(i32) -> ()

  func.func @probe_globals(%arg0: i32) {
    func.call @probe_bypass(%arg0) : (i32) -> ()
    return
  }

  func.func @probe_test(%arg0: i32) {
    return
  }

  func.func @probe_safety(%arg0: i32) {
    return
  }
}
