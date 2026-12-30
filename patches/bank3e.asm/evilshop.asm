evilShopItemNames:
    dw T"EVILSHOP_RUPEES"
    dw T"EVILSHOP_SEASHELLS"
    dw T"EVILSHOP_KEY"

evilShopPostMessage:
    db a"EVILSHOP_FOR_HEART", $ff

EvilShopQuestion:
    ld   a, [$C509] ; carry item
    add  a, a
    jr   z, .noItem ; check if we have something to buy
    sub  $02

    ld   hl, evilShopItemNames
    ld   e, a
    ld   d, b ; b=0
    add  hl, de
    ld   a, [hl+]
    ld   h, [hl]
    ld   l, a

    ld   de, wCustomMessage
    call MessageCopyString
    call MessagePad
    ld   hl, evilShopPostMessage
    call MessageCopyString
    ld   a, $fe
    ld   [de], a

    ld   a, $C9
    call OpenDialogInTable0
    call IncrementEntityState
    ret

.noItem:
    ld   hl, T"EVILSHOP_NO_ITEM"

EvilShopDisplaySimpleMessage:
    ld   de, wCustomMessage
    call MessageCopyString
    ld   a, $C9
    call OpenDialogInTable0
    ret

EvilShopBuy:
    ld   a, [$DB5B]
    cp   $01
    ld   hl, T"EVILSHOP_LAST_HEART"
    jr   z, EvilShopDisplaySimpleMessage
    call TakeHeart

    ld   hl, $C509 ; carry item
    ld   a, [hl]
    dec  a
    ld   [hl], 0
    rst  0
    dw   .Rupees
    dw   .Seashell
    dw   .Key

.Rupees:
    call GetRandomByte
    cp   100
    jr   nc, .Rupees
    add  100
    ld   [wAddRupeeBufferLow], a
    ld   hl, T"EVILSHOP_RUPEES_SUCCESS"
    jp   EvilShopDisplaySimpleMessage

.Seashell:
    call GetRandomByte
    and  3
    jr   z, .Seashell

    ld   h, a
    ld   a, [wSeashellsCount]
    add  a, h
    daa
    ld   [wSeashellsCount], a

    ld   hl, T"EVILSHOP_SEASHELLS_SUCCESS"
    jp   EvilShopDisplaySimpleMessage

.Key:
    call GetRandomByte
    and  $0F
    cp   9 ; D1-D8/D0
    jr   nc, .Key

    push af
    ld   de, $0004
    call AddDungeonItem

    ld   hl, T"EVILSHOP_KEY_SUCCESS"
    ld   de, wCustomMessage
    call MessageCopyString

    pop  af
    cp   8 ; D0
    jr   nz, .NotKeyD0
    ld   a, $FF
.NotKeyD0:
    add  $31
    ld   [wCustomMessage+1], a ; Set the dungeon key number

    ld   a, $C9
    call OpenDialogInTable0
    ret
