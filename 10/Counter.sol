// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title Counter
 * @dev Санауыш келісімшарты модификаторлармен және қате өңдеумен
 * 
 * Зертханалық жұмыс 10 - Мысал 2
 */
contract Counter {
    // Санауыш мәні
    uint256 private count;
    
    // Иесі
    address public owner;
    
    // Pause жағдайы
    bool public paused;
    
    // Максималды мән шегі
    uint256 public constant MAX_COUNT = 1000;
    
    // Оқиғалар
    event Increment(address indexed by, uint256 newValue);
    event Decrement(address indexed by, uint256 newValue);
    event ValueSet(address indexed by, uint256 newValue);
    event Paused(address indexed by);
    event Unpaused(address indexed by);
    
    // Қателер
    error NotOwner();
    error ContractPaused();
    error Underflow();
    error MaxLimitReached();
    error InvalidValue();
    
    // Модификаторлар
    modifier onlyOwner() {
        if (msg.sender != owner) revert NotOwner();
        _;
    }
    
    modifier whenNotPaused() {
        if (paused) revert ContractPaused();
        _;
    }
    
    /**
     * @dev Конструктор
     * @param _initial Бастапқы мән
     */
    constructor(uint256 _initial) {
        if (_initial > MAX_COUNT) revert MaxLimitReached();
        owner = msg.sender;
        count = _initial;
        paused = false;
    }
    
    /**
     * @dev Ағымдағы мәнді алу
     */
    function current() external view returns (uint256) {
        return count;
    }
    
    /**
     * @dev Санауышты +1 арттыру
     */
    function inc() external onlyOwner whenNotPaused {
        if (count >= MAX_COUNT) revert MaxLimitReached();
        
        unchecked {
            count += 1;
        }
        
        emit Increment(msg.sender, count);
    }
    
    /**
     * @dev Санауышты -1 азайту
     */
    function dec() external onlyOwner whenNotPaused {
        if (count == 0) revert Underflow();
        
        unchecked {
            count -= 1;
        }
        
        emit Decrement(msg.sender, count);
    }
    
    /**
     * @dev Мәнді тікелей орнату
     * @param _value Жаңа мән
     */
    function set(uint256 _value) external onlyOwner whenNotPaused {
        if (_value > MAX_COUNT) revert MaxLimitReached();
        
        count = _value;
        emit ValueSet(msg.sender, _value);
    }
    
    /**
     * @dev Келісімшартты pause режиміне қою
     */
    function pause() external onlyOwner {
        paused = true;
        emit Paused(msg.sender);
    }
    
    /**
     * @dev Kelісімшартты unpause режиміне қою
     */
    function unpause() external onlyOwner {
        paused = false;
        emit Unpaused(msg.sender);
    }
    
    /**
     * @dev Иесін ауыстыру
     * @param newOwner Жаңа иесі
     */
    function transferOwnership(address newOwner) external onlyOwner {
        if (newOwner == address(0)) revert InvalidValue();
        owner = newOwner;
    }
}

