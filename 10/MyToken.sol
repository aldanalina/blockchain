// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title MyToken (CampusToken - CAMP)
 * @dev ERC-20 стандартының қарапайым іске асырылуы
 * 
 * Зертханалық жұмыс 10 - Мысал 3
 * 
 * OpenZeppelin пайдаланбай нөлден жазылған нұсқа
 */
contract MyToken {
    // Токен атауы
    string public name = "CampusToken";
    string public symbol = "CAMP";
    uint8 public decimals = 18;
    
    // Жалпы supply
    uint256 public totalSupply;
    
    // Иесі
    address public owner;
    
    // Комиссия әмияны
    address public feeWallet;
    
    // Комиссия пайызы (1% = 100)
    uint256 public feePercent = 100; // 1%
    
    // Балансттар
    mapping(address => uint256) public balanceOf;
    
    // Рұқсаттар (allowances)
    mapping(address => mapping(address => uint256)) public allowance;
    
    // Оқиғалар (ERC-20 стандарты)
    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);
    event Mint(address indexed to, uint256 amount);
    event Burn(address indexed from, uint256 amount);
    
    // Қателер
    error NotOwner();
    error InsufficientBalance();
    error InsufficientAllowance();
    error InvalidAddress();
    error InvalidAmount();
    
    // Модификатор
    modifier onlyOwner() {
        if (msg.sender != owner) revert NotOwner();
        _;
    }
    
    /**
     * @dev Конструктор
     * @param initialSupply Бастапқы supply (decimals ескерілмеген)
     */
    constructor(uint256 initialSupply) {
        owner = msg.sender;
        feeWallet = msg.sender;
        
        // Decimals ескере отырып mint жасау
        uint256 amount = initialSupply * (10 ** uint256(decimals));
        totalSupply = amount;
        balanceOf[msg.sender] = amount;
        
        emit Transfer(address(0), msg.sender, amount);
    }
    
    /**
     * @dev Токен жіберу
     * @param to Алушы адресі
     * @param value Сома
     */
    function transfer(address to, uint256 value) external returns (bool) {
        if (to == address(0)) revert InvalidAddress();
        if (balanceOf[msg.sender] < value) revert InsufficientBalance();
        
        // Комиссия есептеу
        uint256 fee = (value * feePercent) / 10000;
        uint256 amountAfterFee = value - fee;
        
        // Трансфер орындау
        balanceOf[msg.sender] -= value;
        balanceOf[to] += amountAfterFee;
        balanceOf[feeWallet] += fee;
        
        emit Transfer(msg.sender, to, amountAfterFee);
        if (fee > 0) {
            emit Transfer(msg.sender, feeWallet, fee);
        }
        
        return true;
    }
    
    /**
     * @dev Рұқсат беру (approve)
     * @param spender Жұмсаушы адресі
     * @param value Рұқсат берілген сома
     */
    function approve(address spender, uint256 value) external returns (bool) {
        if (spender == address(0)) revert InvalidAddress();
        
        allowance[msg.sender][spender] = value;
        emit Approval(msg.sender, spender, value);
        
        return true;
    }
    
    /**
     * @dev Басқа адрестен токен жіберу (transferFrom)
     * @param from Жіберуші
     * @param to Алушы
     * @param value Сома
     */
    function transferFrom(address from, address to, uint256 value) external returns (bool) {
        if (to == address(0)) revert InvalidAddress();
        if (balanceOf[from] < value) revert InsufficientBalance();
        if (allowance[from][msg.sender] < value) revert InsufficientAllowance();
        
        // Комиссия есептеу
        uint256 fee = (value * feePercent) / 10000;
        uint256 amountAfterFee = value - fee;
        
        // Рұқсатты азайту
        allowance[from][msg.sender] -= value;
        
        // Трансфер орындау
        balanceOf[from] -= value;
        balanceOf[to] += amountAfterFee;
        balanceOf[feeWallet] += fee;
        
        emit Transfer(from, to, amountAfterFee);
        if (fee > 0) {
            emit Transfer(from, feeWallet, fee);
        }
        
        return true;
    }
    
    /**
     * @dev Жаңа токен mint жасау (тек иеге)
     * @param to Алушы
     * @param amount Сома
     */
    function mint(address to, uint256 amount) external onlyOwner {
        if (to == address(0)) revert InvalidAddress();
        if (amount == 0) revert InvalidAmount();
        
        totalSupply += amount;
        balanceOf[to] += amount;
        
        emit Mint(to, amount);
        emit Transfer(address(0), to, amount);
    }
    
    /**
     * @dev Токен burn жасау (тек иеге)
     * @param amount Сома
     */
    function burn(uint256 amount) external onlyOwner {
        if (amount == 0) revert InvalidAmount();
        if (balanceOf[msg.sender] < amount) revert InsufficientBalance();
        
        totalSupply -= amount;
        balanceOf[msg.sender] -= amount;
        
        emit Burn(msg.sender, amount);
        emit Transfer(msg.sender, address(0), amount);
    }
    
    /**
     * @dev Комиссия әмиянын өзгерту
     * @param newFeeWallet Жаңа әмиян
     */
    function setFeeWallet(address newFeeWallet) external onlyOwner {
        if (newFeeWallet == address(0)) revert InvalidAddress();
        feeWallet = newFeeWallet;
    }
    
    /**
     * @dev Комиссия пайызын өзгерту
     * @param newFeePercent Жаңа пайыз (100 = 1%)
     */
    function setFeePercent(uint256 newFeePercent) external onlyOwner {
        if (newFeePercent > 1000) revert InvalidAmount(); // Макс 10%
        feePercent = newFeePercent;
    }
    
    /**
     * @dev Иесін ауыстыру
     * @param newOwner Жаңа иесі
     */
    function transferOwnership(address newOwner) external onlyOwner {
        if (newOwner == address(0)) revert InvalidAddress();
        owner = newOwner;
    }
}

