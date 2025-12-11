// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title SimpleStorage
 * @dev Қарапайым мәнді сақтау және оқу келісімшарты
 * 
 * Зертханалық жұмыс 10 - Мысал 1
 */
contract SimpleStorage {
    // Тұрақта сақталатын мән
    uint256 private stored;
    
    // Иесі (owner) - тек иеге ғана өзгертуге рұқсат беру үшін
    address public owner;
    
    // Соңғы өзгерткен адрес және уақыт
    address public lastModifier;
    uint256 public lastModifiedTime;
    
    // Оқиғалар (Events)
    event Stored(address indexed by, uint256 value, uint256 timestamp);
    event Reset(address indexed by, uint256 timestamp);
    
    // Қателер (Custom Errors) - газ үнемдейді
    error NotOwner();
    error ValueCannotBeZero();
    
    // Модификатор - тек иеге ғана рұқсат
    modifier onlyOwner() {
        if (msg.sender != owner) revert NotOwner();
        _;
    }
    
    /**
     * @dev Конструктор - келісімшарт енгізілгенде орындалады
     */
    constructor() {
        owner = msg.sender;
        stored = 0;
    }
    
    /**
     * @dev Мәнді орнату (тек иеге ғана)
     * @param _value Жаңа мән
     */
    function set(uint256 _value) external onlyOwner {
        if (_value == 0) revert ValueCannotBeZero();
        
        stored = _value;
        lastModifier = msg.sender;
        lastModifiedTime = block.timestamp;
        
        emit Stored(msg.sender, _value, block.timestamp);
    }
    
    /**
     * @dev Мәнді оқу (газ жұмсамайды - view)
     * @return Сақталған мән
     */
    function get() external view returns (uint256) {
        return stored;
    }
    
    /**
     * @dev Мәнді нөлге қайтару (тек иеге ғана)
     */
    function reset() external onlyOwner {
        stored = 0;
        lastModifier = msg.sender;
        lastModifiedTime = block.timestamp;
        
        emit Reset(msg.sender, block.timestamp);
    }
    
    /**
     * @dev Соңғы өзгерту туралы ақпарат
     */
    function getLastModificationInfo() external view returns (
        address modifier,
        uint256 timestamp,
        uint256 value
    ) {
        return (lastModifier, lastModifiedTime, stored);
    }
}

