// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;
import {Warranty} from "../src/Warranty.sol";
interface Vm { function prank(address) external; function warp(uint256) external; function deal(address, uint256) external; function expectRevert(bytes calldata) external; function expectRevert() external; }

/// Calls withdraw again while it is being paid
contract Greedy {
    Warranty w; uint256 public tries;
    constructor(Warranty x) { w = x; }
    function go() external { w.withdraw(); }
    receive() external payable { tries++; try w.withdraw() { tries += 100; } catch {} }
}

contract WarrantyTest {
    Vm constant vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));
    address constant S = address(0x51); address constant B = address(0xB0); address constant X = address(0xBAD);
    address constant J1 = address(0x101); address constant J2 = address(0x102); address constant J3 = address(0x103);
    Warranty w;
    function setUp() public { w = new Warranty([J1, J2, J3]); vm.warp(1000); vm.deal(S, 10 ether); }
    function make(address buyer) internal returns (uint256) { vm.prank(S); return w.open{value: 1 ether}(buyer, 2000, 3000, bytes32(uint256(1))); }
    function vote(address j, uint256 id, bool kept) internal { vm.prank(j); w.vote(id, kept); }

    function test_broken_promise_pays_the_buyer() public {
        uint256 id = make(B); vm.warp(2000); vote(J1, id, false); require(w.owed(B) == 0); vote(J3, id, false);
        require(w.owed(B) == 1 ether && w.owed(S) == 0); vm.prank(B); w.withdraw(); require(B.balance == 1 ether && address(w).balance == 0);
        vm.prank(B); vm.expectRevert(bytes("nothing owed")); w.withdraw();
    }
    function test_kept_promise_pays_the_seller_back() public {
        uint256 id = make(B); vm.warp(2500); vote(J1, id, false); vote(J2, id, true); vote(J3, id, true); require(w.owed(S) == 1 ether && w.owed(B) == 0);
    }
    function test_silent_judges_pay_the_seller_back() public {
        uint256 id = make(B); vm.warp(2999); vote(J1, id, false); vm.expectRevert(bytes("not over")); w.expire(id);
        vm.warp(3000); w.expire(id); require(w.owed(S) == 1 ether); vm.expectRevert(bytes("not over")); w.expire(id);
    }
    function test_who_may_vote_and_when() public {
        uint256 id = make(B);
        vm.prank(J1); vm.expectRevert(bytes("no vote now")); w.vote(id, true);
        vm.warp(2000); vm.prank(X); vm.expectRevert(bytes("not a judge")); w.vote(id, false);
        vote(J1, id, false); vm.prank(J1); vm.expectRevert(bytes("voted already")); w.vote(id, false);
        vote(J2, id, false); vm.prank(J3); vm.expectRevert(bytes("no vote now")); w.vote(id, true);
        id = make2(); vm.warp(3000); vm.prank(J1); vm.expectRevert(bytes("no vote now")); w.vote(id, true);
    }
    function make2() internal returns (uint256) { vm.prank(S); return w.open{value: 1 ether}(B, 2001, 3000, bytes32(uint256(2))); }
    function test_deposits_do_not_mix() public {
        uint256 a = make(B); uint256 b = make(X); vm.warp(2000); vote(J1, a, false); vote(J2, b, false); require(w.owed(B) == 0 && w.owed(X) == 0);
        vote(J2, a, false); require(w.owed(B) == 1 ether && w.owed(X) == 0 && address(w).balance == 2 ether);
    }
    function test_no_second_payment_while_being_paid() public {
        Greedy g = new Greedy(w); uint256 a = make(address(g)); make(B); vm.warp(2000); vote(J1, a, false); vote(J2, a, false);
        g.go(); require(g.tries() == 1 && address(g).balance == 1 ether && address(w).balance == 1 ether);
    }
    function test_bad_deposits() public {
        vm.prank(S); vm.expectRevert(bytes("bad deposit")); w.open(B, 2000, 3000, bytes32(uint256(1)));
        vm.prank(S); vm.expectRevert(bytes("bad deposit")); w.open{value: 1}(S, 2000, 3000, bytes32(uint256(1)));
        vm.prank(S); vm.expectRevert(bytes("bad deposit")); w.open{value: 1}(B, 999, 3000, bytes32(uint256(1)));
        vm.prank(S); vm.expectRevert(bytes("bad deposit")); w.open{value: 1}(B, 2000, 2000, bytes32(uint256(1)));
        vm.expectRevert(bytes("three different judges")); new Warranty([J1, J1, J2]);
    }
    /// Whatever the judges do and in whatever order: the contract always holds exactly what it still owes, and nobody gets more than was put in
    function testFuzz_money_is_conserved(uint256 seed) public {
        uint256 open_ = 0; address[3] memory J = [J1, J2, J3];
        for (uint256 i = 0; i < 4; i++) { make(B); open_ += 1 ether; }
        for (uint256 k = 0; k < 30; k++) {
            seed = uint256(keccak256(abi.encode(seed))); vm.warp(1900 + k * 40); uint256 id = seed % 4; address j = J[(seed >> 8) % 3];
            if ((seed >> 16) % 5 == 0) { try w.expire(id) {} catch {} }
            else if ((seed >> 16) % 5 == 1) { address p = (seed >> 24) % 2 == 0 ? S : B; vm.prank(p); try w.withdraw() {} catch {} }
            else { vm.prank(j); try w.vote(id, (seed >> 24) % 2 == 0) {} catch {} }
            uint256 locked = 0; for (uint256 i = 0; i < 4; i++) { (,, uint256 a,,,,,, bool closed) = w.deposits(i); if (!closed) locked += a; }
            require(address(w).balance == locked + w.owed(S) + w.owed(B), "money lost or made"); require(S.balance + B.balance + address(w).balance == 10 ether, "total changed");
        }
    }
}
