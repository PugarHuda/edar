// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

/// A deposit behind a forecast. Whoever sells forecasts (a miner, for example) puts TAO behind a written promise, such as "over 30 days the true error
/// is at most 1.2 times the uncertainty we state". If two of the three judges say that the promise was broken, the buyer gets the deposit; if two say it
/// was kept, or if they stay silent until the last day, the seller gets it back. The promise itself is a text; its sha256 is on chain, so nobody can change it later.
/// The judges are trusted: the contract cannot see satellites. What they decide on is public, so everybody can redo the sum (python hasil.py periksa).
contract Warranty {
    struct Deposit { address seller; address buyer; uint256 amount; uint64 from; uint64 until; bytes32 terms; uint8 kept; uint8 broken; bool closed; }
    address[3] public judges;
    Deposit[] public deposits;
    mapping(address => uint256) public owed;
    mapping(uint256 => mapping(address => bool)) public voted;
    event Opened(uint256 indexed id, address indexed seller, address indexed buyer, uint256 amount, uint64 from, uint64 until, bytes32 terms);
    event Vote(uint256 indexed id, address indexed judge, bool kept);
    event Closed(uint256 indexed id, address indexed to, uint256 amount);

    constructor(address[3] memory j) {
        require(j[0] != address(0) && j[1] != address(0) && j[2] != address(0) && j[0] != j[1] && j[0] != j[2] && j[1] != j[2], "three different judges");
        judges = j;
    }

    /// The judges can vote between `from` and `until` (unix seconds).
    function open(address buyer, uint64 from, uint64 until, bytes32 terms) external payable returns (uint256 id) {
        require(msg.value > 0 && buyer != address(0) && buyer != msg.sender && from >= block.timestamp && until > from && terms != 0, "bad deposit");
        id = deposits.length;
        deposits.push(Deposit(msg.sender, buyer, msg.value, from, until, terms, 0, 0, false));
        emit Opened(id, msg.sender, buyer, msg.value, from, until, terms);
    }

    function vote(uint256 id, bool kept) external {
        Deposit storage d = deposits[id];
        require(msg.sender == judges[0] || msg.sender == judges[1] || msg.sender == judges[2], "not a judge");
        require(!d.closed && block.timestamp >= d.from && block.timestamp < d.until, "no vote now");
        require(!voted[id][msg.sender], "voted already");
        voted[id][msg.sender] = true;
        emit Vote(id, msg.sender, kept);
        if (kept) { if (++d.kept == 2) close(id, d, d.seller); }
        else if (++d.broken == 2) close(id, d, d.buyer);
    }

    /// No two judges agreed in time: back to the seller. Anybody may call this.
    function expire(uint256 id) external {
        Deposit storage d = deposits[id];
        require(!d.closed && block.timestamp >= d.until, "not over");
        close(id, d, d.seller);
    }

    function close(uint256 id, Deposit storage d, address to) private {
        d.closed = true;
        owed[to] += d.amount;
        emit Closed(id, to, d.amount);
    }

    function withdraw() external {
        uint256 x = owed[msg.sender];
        require(x > 0, "nothing owed");
        owed[msg.sender] = 0;
        (bool ok,) = msg.sender.call{value: x}("");
        require(ok, "transfer failed");
    }
}
