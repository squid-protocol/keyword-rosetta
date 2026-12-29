// keyword rosetta control shell: apex / main
/*
Graph Decoy: this block comment contains a fake function call.
phantom_decoy_call();
*/
// Author: keyword-rosetta generator
// @description dispatch each probe once
// decoy: this suite never calls emptyRecycleBin and no while loop lives outside prose
Type.forName('a');

static Integer entry(Integer argv) {
    probeBranch(argv);
    probeIo(argv);
    probeRisk(argv);
    return 0;
}

global static Integer probeBranch(Integer flag) {
    if (flag > 0) {
        return 1;
    } else {
        return 2;
    }
    for (;;) {}
}

global static Integer probeIo(Integer route) {
    Account first = [SELECT Id FROM Account];
    Account second = [SELECT Id FROM Contact];
    Account third = [SELECT Id FROM Lead];
    return route;
}

global static Integer probeRisk(Integer payload) {
    Database.emptyRecycleBin(payload);
    System.abortJob(payload);
    return payload;
}

