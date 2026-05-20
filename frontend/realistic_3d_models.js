// Realistic 3D Automotive Parts Library
// This creates detailed, realistic 3D models of automotive components

class RealisticAutomotiveParts {
    
    static createBrakeRotor() {
        const group = new THREE.Group();
        
        // Main rotor disc with realistic thickness and size
        const rotorGeometry = new THREE.CylinderGeometry(7, 7, 1.2, 64);
        const rotorMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x444444,
            shininess: 100,
            specular: 0x888888,
            bumpScale: 0.1
        });
        const rotor = new THREE.Mesh(rotorGeometry, rotorMaterial);
        
        // Ventilated disc - inner disc
        const innerDiscGeometry = new THREE.CylinderGeometry(6.5, 6.5, 1.0, 64);
        const innerDisc = new THREE.Mesh(innerDiscGeometry, rotorMaterial);
        innerDisc.position.y = 0.1;
        
        // Cooling vanes - realistic curved vanes
        for (let i = 0; i < 48; i++) {
            const angle = (i / 48) * Math.PI * 2;
            const vaneGeometry = new THREE.BoxGeometry(0.4, 0.8, 4);
            const vane = new THREE.Mesh(vaneGeometry, rotorMaterial);
            vane.position.set(
                Math.cos(angle) * 4,
                0,
                Math.sin(angle) * 4
            );
            vane.rotation.y = angle + Math.PI / 24; // Curved vanes
            group.add(vane);
        }
        
        // Center hub with proper hub face
        const hubGeometry = new THREE.CylinderGeometry(3, 3, 1.5, 32);
        const hubMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x333333,
            shininess: 80
        });
        const hub = new THREE.Mesh(hubGeometry, hubMaterial);
        hub.position.y = 0.3;
        
        // Lug bolt holes - 5x114.3 pattern (common)
        for (let i = 0; i < 5; i++) {
            const angle = (i / 5) * Math.PI * 2;
            const holeGeometry = new THREE.CylinderGeometry(0.6, 0.6, 1.8, 16);
            const holeMaterial = new THREE.MeshPhongMaterial({ color: 0x000000 });
            const hole = new THREE.Mesh(holeGeometry, holeMaterial);
            hole.position.set(
                Math.cos(angle) * 2.3,
                0.3,
                Math.sin(angle) * 2.3
            );
            group.add(hole);
        }
        
        // Center bore
        const centerBoreGeometry = new THREE.CylinderGeometry(1.5, 1.5, 1.8, 24);
        const centerBore = new THREE.Mesh(centerBoreGeometry, new THREE.MeshPhongMaterial({ color: 0x000000 }));
        centerBore.position.y = 0.3;
        
        group.add(rotor);
        group.add(innerDisc);
        group.add(hub);
        group.add(centerBore);
        
        return group;
    }
    
    static createPiston() {
        const group = new THREE.Group();
        
        // Piston crown (top)
        const crownGeometry = new THREE.CylinderGeometry(2.5, 2.5, 1, 32);
        const pistonMaterial = new THREE.MeshPhongMaterial({ 
            color: 0xcccccc,
            shininess: 150,
            specular: 0x444444
        });
        const crown = new THREE.Mesh(crownGeometry, pistonMaterial);
        crown.position.y = 2.5;
        
        // Piston skirt
        const skirtGeometry = new THREE.CylinderGeometry(2.4, 2.3, 4, 32);
        const skirt = new THREE.Mesh(skirtGeometry, pistonMaterial);
        skirt.position.y = 0;
        
        // Piston rings (3 rings typical)
        for (let i = 0; i < 3; i++) {
            const ringGeometry = new THREE.TorusGeometry(2.5, 0.1, 8, 32);
            const ringMaterial = new THREE.MeshPhongMaterial({ color: 0x222222 });
            const ring = new THREE.Mesh(ringGeometry, ringMaterial);
            ring.position.y = 2.2 - (i * 0.4);
            ring.rotation.x = Math.PI / 2;
            group.add(ring);
        }
        
        // Gudgeon pin (wrist pin)
        const pinGeometry = new THREE.CylinderGeometry(0.4, 0.4, 3, 16);
        const pinMaterial = new THREE.MeshPhongMaterial({ color: 0x666666 });
        const pin = new THREE.Mesh(pinGeometry, pinMaterial);
        pin.position.y = -1.5;
        pin.rotation.z = Math.PI / 2;
        
        // Pin bosses
        const bossGeometry = new THREE.BoxGeometry(1, 1.5, 0.8);
        const boss1 = new THREE.Mesh(bossGeometry, pistonMaterial);
        boss1.position.set(1.2, -1.5, 0);
        const boss2 = new THREE.Mesh(bossGeometry, pistonMaterial);
        boss2.position.set(-1.2, -1.5, 0);
        
        group.add(crown);
        group.add(skirt);
        group.add(pin);
        group.add(boss1);
        group.add(boss2);
        
        return group;
    }
    
    static createAlternator() {
        const group = new THREE.Group();
        
        // Main housing - realistic alternator shape
        const housingGeometry = new THREE.SphereGeometry(3, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.6);
        const housingMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x333333,
            shininess: 50
        });
        const housing = new THREE.Mesh(housingGeometry, housingMaterial);
        
        // Front cover
        const frontCoverGeometry = new THREE.CylinderGeometry(2.8, 2.8, 0.5, 32);
        const frontCover = new THREE.Mesh(frontCoverGeometry, housingMaterial);
        frontCover.position.y = 2;
        
        // Rear cover
        const rearCoverGeometry = new THREE.CylinderGeometry(2.5, 2.5, 0.8, 32);
        const rearCover = new THREE.Mesh(rearCoverGeometry, housingMaterial);
        rearCover.position.y = -2;
        
        // Pulley
        const pulleyGeometry = new THREE.CylinderGeometry(1.5, 1.5, 1, 32);
        const pulleyMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x222222,
            shininess: 100
        });
        const pulley = new THREE.Mesh(pulleyGeometry, pulleyMaterial);
        pulley.position.y = 3;
        
        // Pulley grooves
        for (let i = 0; i < 4; i++) {
            const grooveGeometry = new THREE.TorusGeometry(1.4 - (i * 0.1), 0.05, 8, 32);
            const groove = new THREE.Mesh(grooveGeometry, pulleyMaterial);
            groove.position.y = 3 + (i * 0.15) - 0.2;
            groove.rotation.x = Math.PI / 2;
            group.add(groove);
        }
        
        // Cooling fins
        for (let i = 0; i < 12; i++) {
            const angle = (i / 12) * Math.PI * 2;
            const finGeometry = new THREE.BoxGeometry(0.1, 1.5, 0.3);
            const finMaterial = new THREE.MeshPhongMaterial({ color: 0x444444 });
            const fin = new THREE.Mesh(finGeometry, finMaterial);
            fin.position.set(
                Math.cos(angle) * 2.5,
                0,
                Math.sin(angle) * 2.5
            );
            fin.rotation.y = angle;
            group.add(fin);
        }
        
        // Electrical connections
        const terminalGeometry = new THREE.BoxGeometry(0.8, 0.4, 1.2);
        const terminalMaterial = new THREE.MeshPhongMaterial({ color: 0x8B4513 }); // Brown
        const terminal = new THREE.Mesh(terminalGeometry, terminalMaterial);
        terminal.position.set(2, -1, 0);
        
        group.add(housing);
        group.add(frontCover);
        group.add(rearCover);
        group.add(pulley);
        group.add(terminal);
        
        return group;
    }
    
    static createSparkPlug() {
        const group = new THREE.Group();
        
        // Thread section (steel)
        const threadGeometry = new THREE.CylinderGeometry(0.6, 0.6, 2, 16);
        const threadMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x666666,
            shininess: 100
        });
        const thread = new THREE.Mesh(threadGeometry, threadMaterial);
        thread.position.y = -1;
        
        // Thread grooves
        for (let i = 0; i < 12; i++) {
            const grooveGeometry = new THREE.TorusGeometry(0.58, 0.05, 4, 16);
            const groove = new THREE.Mesh(grooveGeometry, threadMaterial);
            groove.position.y = -2 + (i * 0.16);
            groove.rotation.x = Math.PI / 2;
            group.add(groove);
        }
        
        // Hex nut
        const hexGeometry = new THREE.CylinderGeometry(1, 1, 0.8, 6);
        const hexMaterial = new THREE.MeshPhongMaterial({ color: 0x888888 });
        const hex = new THREE.Mesh(hexGeometry, hexMaterial);
        hex.position.y = 0.4;
        
        // Body/Shell
        const bodyGeometry = new THREE.CylinderGeometry(0.8, 0.8, 3, 16);
        const bodyMaterial = new THREE.MeshPhongMaterial({ 
            color: 0xffffff,
            shininess: 80
        });
        const body = new THREE.Mesh(bodyGeometry, bodyMaterial);
        body.position.y = 2.5;
        
        // Terminal end
        const terminalGeometry = new THREE.CylinderGeometry(0.4, 0.4, 1, 8);
        const terminalMaterial = new THREE.MeshPhongMaterial({ color: 0x333333 });
        const terminal = new THREE.Mesh(terminalGeometry, terminalMaterial);
        terminal.position.y = 4.5;
        
        // Center electrode
        const electrodeGeometry = new THREE.CylinderGeometry(0.05, 0.05, 0.8, 8);
        const electrodeMaterial = new THREE.MeshPhongMaterial({ color: 0xffffcc });
        const electrode = new THREE.Mesh(electrodeGeometry, electrodeMaterial);
        electrode.position.y = -2.4;
        
        // Ground electrode
        const groundGeometry = new THREE.BoxGeometry(0.3, 0.1, 0.8);
        const groundElectrode = new THREE.Mesh(groundGeometry, threadMaterial);
        groundElectrode.position.set(0.4, -2.2, 0);
        
        group.add(thread);
        group.add(hex);
        group.add(body);
        group.add(terminal);
        group.add(electrode);
        group.add(groundElectrode);
        
        return group;
    }
    
    static createRadiator() {
        const group = new THREE.Group();
        
        // Main radiator core
        const coreGeometry = new THREE.BoxGeometry(8, 6, 1.5);
        const coreMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x888888,
            shininess: 50
        });
        const core = new THREE.Mesh(coreGeometry, coreMaterial);
        
        // Cooling fins - horizontal
        for (let i = 0; i < 30; i++) {
            const finGeometry = new THREE.BoxGeometry(7.8, 0.05, 1.3);
            const finMaterial = new THREE.MeshPhongMaterial({ color: 0xaaaaaa });
            const fin = new THREE.Mesh(finGeometry, finMaterial);
            fin.position.y = -2.8 + (i * 0.19);
            group.add(fin);
        }
        
        // Cooling tubes - vertical
        for (let i = 0; i < 15; i++) {
            const tubeGeometry = new THREE.CylinderGeometry(0.1, 0.1, 6, 8);
            const tubeMaterial = new THREE.MeshPhongMaterial({ color: 0x666666 });
            const tube = new THREE.Mesh(tubeGeometry, tubeMaterial);
            tube.position.x = -3.5 + (i * 0.5);
            tube.rotation.z = Math.PI / 2;
            group.add(tube);
        }
        
        // Top tank
        const topTankGeometry = new THREE.BoxGeometry(8.5, 1, 2);
        const tankMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x222222,
            shininess: 80
        });
        const topTank = new THREE.Mesh(topTankGeometry, tankMaterial);
        topTank.position.y = 3.5;
        
        // Bottom tank
        const bottomTank = new THREE.Mesh(topTankGeometry, tankMaterial);
        bottomTank.position.y = -3.5;
        
        // Inlet/Outlet necks
        const inletGeometry = new THREE.CylinderGeometry(0.8, 0.8, 1.5, 16);
        const inlet = new THREE.Mesh(inletGeometry, tankMaterial);
        inlet.position.set(-3, 3.5, 1.5);
        inlet.rotation.x = Math.PI / 2;
        
        const outlet = new THREE.Mesh(inletGeometry, tankMaterial);
        outlet.position.set(3, -3.5, 1.5);
        outlet.rotation.x = Math.PI / 2;
        
        // Side brackets
        const bracketGeometry = new THREE.BoxGeometry(0.3, 1, 0.5);
        const bracketMaterial = new THREE.MeshPhongMaterial({ color: 0x333333 });
        const leftBracket = new THREE.Mesh(bracketGeometry, bracketMaterial);
        leftBracket.position.set(-4.5, 0, 0);
        const rightBracket = new THREE.Mesh(bracketGeometry, bracketMaterial);
        rightBracket.position.set(4.5, 0, 0);
        
        group.add(core);
        group.add(topTank);
        group.add(bottomTank);
        group.add(inlet);
        group.add(outlet);
        group.add(leftBracket);
        group.add(rightBracket);
        
        return group;
    }
    
    static createOilFilter() {
        const group = new THREE.Group();
        
        // Main canister
        const canisterGeometry = new THREE.CylinderGeometry(2, 2, 5, 32);
        const canisterMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x1a1a1a,
            shininess: 100
        });
        const canister = new THREE.Mesh(canisterGeometry, canisterMaterial);
        
        // Filter paper pleats (visible through cutout)
        const pleatsGeometry = new THREE.CylinderGeometry(1.8, 1.8, 4.5, 24);
        const pleatsMaterial = new THREE.MeshPhongMaterial({ 
            color: 0xffffcc,
            transparent: true,
            opacity: 0.8
        });
        const pleats = new THREE.Mesh(pleatsGeometry, pleatsMaterial);
        pleats.position.y = 0;
        
        // Top cap with threads
        const topCapGeometry = new THREE.CylinderGeometry(2.1, 2.1, 0.5, 32);
        const topCap = new THREE.Mesh(topCapGeometry, canisterMaterial);
        topCap.position.y = 2.75;
        
        // Thread ridges on top
        for (let i = 0; i < 8; i++) {
            const ridgeGeometry = new THREE.TorusGeometry(2.05, 0.05, 4, 32);
            const ridge = new THREE.Mesh(ridgeGeometry, canisterMaterial);
            ridge.position.y = 2.4 + (i * 0.08);
            ridge.rotation.x = Math.PI / 2;
            group.add(ridge);
        }
        
        // Bottom plate
        const bottomGeometry = new THREE.CylinderGeometry(2, 2, 0.3, 32);
        const bottom = new THREE.Mesh(bottomGeometry, canisterMaterial);
        bottom.position.y = -2.65;
        
        // Drain holes
        for (let i = 0; i < 6; i++) {
            const angle = (i / 6) * Math.PI * 2;
            const holeGeometry = new THREE.CylinderGeometry(0.2, 0.2, 0.4, 8);
            const hole = new THREE.Mesh(holeGeometry, new THREE.MeshPhongMaterial({ color: 0x000000 }));
            hole.position.set(
                Math.cos(angle) * 1.5,
                -2.65,
                Math.sin(angle) * 1.5
            );
            group.add(hole);
        }
        
        // Center tube
        const centerTubeGeometry = new THREE.CylinderGeometry(0.4, 0.4, 5, 16);
        const centerTubeMaterial = new THREE.MeshPhongMaterial({ color: 0x666666 });
        const centerTube = new THREE.Mesh(centerTubeGeometry, centerTubeMaterial);
        
        group.add(canister);
        group.add(pleats);
        group.add(topCap);
        group.add(bottom);
        group.add(centerTube);
        
        return group;
    }
    
    static createGenericPart(partName) {
        const group = new THREE.Group();
        
        // Create a more interesting generic shape based on part type
        const materialColor = this.getPartColor(partName);
        const material = new THREE.MeshPhongMaterial({ 
            color: materialColor,
            shininess: 60
        });
        
        // Create shape based on part characteristics
        let geometry;
        if (partName.includes('engine') || partName.includes('block')) {
            geometry = new THREE.BoxGeometry(4, 3, 2);
        } else if (partName.includes('shaft') || partName.includes('rod')) {
            geometry = new THREE.CylinderGeometry(0.5, 0.5, 4, 16);
        } else if (partName.includes('filter') || partName.includes('tank')) {
            geometry = new THREE.CylinderGeometry(2, 2, 3, 16);
        } else if (partName.includes('pump') || partName.includes('motor')) {
            geometry = new THREE.SphereGeometry(2, 16, 12);
        } else {
            geometry = new THREE.BoxGeometry(2, 2, 2);
        }
        
        const mesh = new THREE.Mesh(geometry, material);
        group.add(mesh);
        
        // Add text label
        const loader = new THREE.FontLoader();
        // Note: In a real implementation, you'd load a font file
        // For now, we'll skip the text or use a simple approach
        
        return group;
    }
    
    static getPartColor(partName) {
        const colorMap = {
            'alternator': 0x333333,
            'brake_rotor': 0x444444,
            'piston': 0xcccccc,
            'spark_plug': 0xffffff,
            'radiator': 0x888888,
            'oil_filter': 0x1a1a1a,
            'engine': 0x222222,
            'fuel_injector': 0x666666,
            'turbocharger': 0x555555,
            'exhaust_pipe': 0x333333,
            'suspension_arm': 0x444444,
            'wheel_hub': 0x666666,
            'brake_pad': 0x8B4513,
            'timing_belt': 0x000000,
            'water_pump': 0x555555,
            'steering_rack': 0x666666
        };
        
        return colorMap[partName] || 0x666666;
    }
    
    static createFuelInjector() {
        const group = new THREE.Group();
        
        // Main body - characteristic fuel injector shape
        const bodyGeometry = new THREE.CylinderGeometry(0.8, 0.6, 4, 16);
        const bodyMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x333333,
            shininess: 80
        });
        const body = new THREE.Mesh(bodyGeometry, bodyMaterial);
        body.position.y = 0;
        
        // Nozzle tip
        const nozzleGeometry = new THREE.CylinderGeometry(0.3, 0.2, 1, 12);
        const nozzleMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x666666,
            shininess: 120
        });
        const nozzle = new THREE.Mesh(nozzleGeometry, nozzleMaterial);
        nozzle.position.y = -2.5;
        
        // Electrical connector
        const connectorGeometry = new THREE.BoxGeometry(1.2, 0.8, 0.6);
        const connectorMaterial = new THREE.MeshPhongMaterial({ color: 0x1a1a1a });
        const connector = new THREE.Mesh(connectorGeometry, connectorMaterial);
        connector.position.y = 2.5;
        
        // Fuel rail connection
        const railConnGeometry = new THREE.CylinderGeometry(0.4, 0.4, 0.8, 12);
        const railConn = new THREE.Mesh(railConnGeometry, bodyMaterial);
        railConn.position.y = 1.8;
        railConn.rotation.z = Math.PI / 2;
        
        // O-rings
        for (let i = 0; i < 3; i++) {
            const ringGeometry = new THREE.TorusGeometry(0.65, 0.05, 6, 16);
            const ringMaterial = new THREE.MeshPhongMaterial({ color: 0x000000 });
            const ring = new THREE.Mesh(ringGeometry, ringMaterial);
            ring.position.y = -1 + (i * 0.8);
            ring.rotation.x = Math.PI / 2;
            group.add(ring);
        }
        
        group.add(body);
        group.add(nozzle);
        group.add(connector);
        group.add(railConn);
        
        return group;
    }
    
    static createTurbocharger() {
        const group = new THREE.Group();
        
        // Compressor housing
        const compressorGeometry = new THREE.SphereGeometry(3, 24, 16);
        const compressorMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x444444,
            shininess: 90
        });
        const compressor = new THREE.Mesh(compressorGeometry, compressorMaterial);
        compressor.position.x = -2;
        
        // Turbine housing
        const turbineGeometry = new THREE.SphereGeometry(2.8, 24, 16);
        const turbineMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x666666,
            shininess: 100
        });
        const turbine = new THREE.Mesh(turbineGeometry, turbineMaterial);
        turbine.position.x = 2;
        
        // Center housing (CHRA)
        const centerGeometry = new THREE.CylinderGeometry(1.8, 1.8, 4, 16);
        const centerMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x555555,
            shininess: 80
        });
        const center = new THREE.Mesh(centerGeometry, centerMaterial);
        center.rotation.z = Math.PI / 2;
        
        // Intake pipe
        const intakeGeometry = new THREE.CylinderGeometry(1.2, 1.2, 2, 16);
        const intakeMaterial = new THREE.MeshPhongMaterial({ color: 0x222222 });
        const intake = new THREE.Mesh(intakeGeometry, intakeMaterial);
        intake.position.set(-4, 1, 0);
        intake.rotation.z = Math.PI / 4;
        
        // Exhaust pipe
        const exhaustGeometry = new THREE.CylinderGeometry(1, 1, 2, 16);
        const exhaust = new THREE.Mesh(exhaustGeometry, intakeMaterial);
        exhaust.position.set(4, -1, 0);
        exhaust.rotation.z = -Math.PI / 4;
        
        // Oil lines
        const oilLineGeometry = new THREE.CylinderGeometry(0.2, 0.2, 1.5, 8);
        const oilLineMaterial = new THREE.MeshPhongMaterial({ color: 0x8B4513 });
        const oilLineIn = new THREE.Mesh(oilLineGeometry, oilLineMaterial);
        oilLineIn.position.set(0, 2, 1);
        const oilLineOut = new THREE.Mesh(oilLineGeometry, oilLineMaterial);
        oilLineOut.position.set(0, -2, 1);
        
        group.add(compressor);
        group.add(turbine);
        group.add(center);
        group.add(intake);
        group.add(exhaust);
        group.add(oilLineIn);
        group.add(oilLineOut);
        
        return group;
    }
    
    static createEngine() {
        const group = new THREE.Group();
        
        // Engine block
        const blockGeometry = new THREE.BoxGeometry(6, 4, 8);
        const blockMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x333333,
            shininess: 60
        });
        const block = new THREE.Mesh(blockGeometry, blockMaterial);
        
        // Cylinder head
        const headGeometry = new THREE.BoxGeometry(5.5, 2, 7.5);
        const headMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x444444,
            shininess: 70
        });
        const head = new THREE.Mesh(headGeometry, headMaterial);
        head.position.y = 3;
        
        // Oil pan
        const oilPanGeometry = new THREE.BoxGeometry(5.5, 1.5, 7);
        const oilPanMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x222222,
            shininess: 40
        });
        const oilPan = new THREE.Mesh(oilPanGeometry, oilPanMaterial);
        oilPan.position.y = -2.75;
        
        // Valve cover
        const valveCoverGeometry = new THREE.BoxGeometry(5, 0.8, 7);
        const valveCoverMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x666666,
            shininess: 80
        });
        const valveCover = new THREE.Mesh(valveCoverGeometry, valveCoverMaterial);
        valveCover.position.y = 4.4;
        
        // Intake manifold
        const intakeGeometry = new THREE.BoxGeometry(4, 1.5, 6);
        const intakeMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x555555,
            shininess: 90
        });
        const intake = new THREE.Mesh(intakeGeometry, intakeMaterial);
        intake.position.set(0, 5, 1);
        
        // Exhaust manifold
        const exhaustGeometry = new THREE.BoxGeometry(3.5, 1.2, 5.5);
        const exhaustMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x444444,
            shininess: 70
        });
        const exhaust = new THREE.Mesh(exhaustGeometry, exhaustMaterial);
        exhaust.position.set(0, 3.5, -2);
        
        // Cylinder bores (visible from side)
        for (let i = 0; i < 4; i++) {
            const boreGeometry = new THREE.CylinderGeometry(0.8, 0.8, 4.2, 16);
            const boreMaterial = new THREE.MeshPhongMaterial({ 
                color: 0x111111,
                transparent: true,
                opacity: 0.7
            });
            const bore = new THREE.Mesh(boreGeometry, boreMaterial);
            bore.position.set(0, 0, -2.5 + (i * 1.7));
            bore.rotation.x = Math.PI / 2;
            group.add(bore);
        }
        
        group.add(block);
        group.add(head);
        group.add(oilPan);
        group.add(valveCover);
        group.add(intake);
        group.add(exhaust);
        
        return group;
    }
    
    static createWheelHub() {
        const group = new THREE.Group();
        
        // Main hub body
        const hubGeometry = new THREE.CylinderGeometry(3, 3, 2.5, 32);
        const hubMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x666666,
            shininess: 100
        });
        const hub = new THREE.Mesh(hubGeometry, hubMaterial);
        
        // Hub face with bolt pattern
        const faceGeometry = new THREE.CylinderGeometry(3.2, 3.2, 0.3, 32);
        const face = new THREE.Mesh(faceGeometry, hubMaterial);
        face.position.y = 1.4;
        
        // Lug bolt holes - 5x114.3 pattern
        for (let i = 0; i < 5; i++) {
            const angle = (i / 5) * Math.PI * 2;
            const holeGeometry = new THREE.CylinderGeometry(0.6, 0.6, 0.5, 16);
            const holeMaterial = new THREE.MeshPhongMaterial({ color: 0x000000 });
            const hole = new THREE.Mesh(holeGeometry, holeMaterial);
            hole.position.set(
                Math.cos(angle) * 2.3,
                1.4,
                Math.sin(angle) * 2.3
            );
            group.add(hole);
        }
        
        // Center bore
        const centerBoreGeometry = new THREE.CylinderGeometry(1.5, 1.5, 2.8, 24);
        const centerBore = new THREE.Mesh(centerBoreGeometry, new THREE.MeshPhongMaterial({ color: 0x000000 }));
        
        // Bearing races
        const innerRaceGeometry = new THREE.TorusGeometry(2.2, 0.3, 8, 24);
        const outerRaceGeometry = new THREE.TorusGeometry(2.8, 0.3, 8, 24);
        const raceMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x888888,
            shininess: 150
        });
        const innerRace = new THREE.Mesh(innerRaceGeometry, raceMaterial);
        const outerRace = new THREE.Mesh(outerRaceGeometry, raceMaterial);
        innerRace.rotation.x = Math.PI / 2;
        outerRace.rotation.x = Math.PI / 2;
        innerRace.position.y = 0.5;
        outerRace.position.y = -0.5;
        
        // ABS sensor ring
        const absRingGeometry = new THREE.TorusGeometry(2.5, 0.1, 6, 48);
        const absRingMaterial = new THREE.MeshPhongMaterial({ color: 0x111111 });
        const absRing = new THREE.Mesh(absRingGeometry, absRingMaterial);
        absRing.rotation.x = Math.PI / 2;
        absRing.position.y = -1;
        
        group.add(hub);
        group.add(face);
        group.add(centerBore);
        group.add(innerRace);
        group.add(outerRace);
        group.add(absRing);
        
        return group;
    }
    
    static createWheelBearing() {
        const group = new THREE.Group();
        
        // Outer race
        const outerRaceGeometry = new THREE.CylinderGeometry(3, 3, 2, 32);
        const raceMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x888888,
            shininess: 150,
            specular: 0x444444
        });
        const outerRace = new THREE.Mesh(outerRaceGeometry, raceMaterial);
        
        // Inner race
        const innerRaceGeometry = new THREE.CylinderGeometry(2, 2, 1.8, 32);
        const innerRace = new THREE.Mesh(innerRaceGeometry, raceMaterial);
        
        // Rolling elements (balls)
        for (let i = 0; i < 12; i++) {
            const angle = (i / 12) * Math.PI * 2;
            const ballGeometry = new THREE.SphereGeometry(0.3, 12, 8);
            const ballMaterial = new THREE.MeshPhongMaterial({ 
                color: 0xcccccc,
                shininess: 200
            });
            const ball = new THREE.Mesh(ballGeometry, ballMaterial);
            ball.position.set(
                Math.cos(angle) * 2.5,
                0,
                Math.sin(angle) * 2.5
            );
            group.add(ball);
        }
        
        // Cage/Retainer
        const cageGeometry = new THREE.TorusGeometry(2.5, 0.15, 8, 24);
        const cageMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x8B7355,
            shininess: 60
        });
        const cage = new THREE.Mesh(cageGeometry, cageMaterial);
        cage.rotation.x = Math.PI / 2;
        
        // Seals
        const sealGeometry = new THREE.TorusGeometry(2.8, 0.2, 6, 24);
        const sealMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x000000,
            shininess: 20
        });
        const topSeal = new THREE.Mesh(sealGeometry, sealMaterial);
        const bottomSeal = new THREE.Mesh(sealGeometry, sealMaterial);
        topSeal.rotation.x = Math.PI / 2;
        bottomSeal.rotation.x = Math.PI / 2;
        topSeal.position.y = 0.9;
        bottomSeal.position.y = -0.9;
        
        group.add(outerRace);
        group.add(innerRace);
        group.add(cage);
        group.add(topSeal);
        group.add(bottomSeal);
        
        return group;
    }

    static createSteeringRack() {
        const group = new THREE.Group();
        
        // Main rack housing - elongated aluminum housing
        const housingGeometry = new THREE.BoxGeometry(12, 2, 3);
        const housingMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x666666,
            shininess: 80,
            specular: 0x333333
        });
        const housing = new THREE.Mesh(housingGeometry, housingMaterial);
        
        // Rack gear (visible through cutaway)
        const rackGeometry = new THREE.CylinderGeometry(0.4, 0.4, 10, 16);
        const rackMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x888888,
            shininess: 120
        });
        const rack = new THREE.Mesh(rackGeometry, rackMaterial);
        rack.rotation.z = Math.PI / 2;
        rack.position.y = -0.2;
        
        // Rack teeth (gear teeth on the rack)
        for (let i = 0; i < 20; i++) {
            const toothGeometry = new THREE.BoxGeometry(0.2, 0.3, 0.2);
            const tooth = new THREE.Mesh(toothGeometry, rackMaterial);
            tooth.position.set(-4.5 + (i * 0.5), 0.2, 0);
            group.add(tooth);
        }
        
        // Pinion gear housing (where steering column connects)
        const pinionHousingGeometry = new THREE.CylinderGeometry(1.5, 1.5, 2.5, 16);
        const pinionHousing = new THREE.Mesh(pinionHousingGeometry, housingMaterial);
        pinionHousing.position.set(0, 2, 0);
        pinionHousing.rotation.x = Math.PI / 2;
        
        // Pinion gear
        const pinionGeometry = new THREE.CylinderGeometry(0.8, 0.8, 1.5, 12);
        const pinion = new THREE.Mesh(pinionGeometry, rackMaterial);
        pinion.position.set(0, 1.5, 0);
        pinion.rotation.x = Math.PI / 2;
        
        // Tie rod ends (left and right)
        const tieRodGeometry = new THREE.CylinderGeometry(0.3, 0.3, 3, 12);
        const tieRodMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x555555,
            shininess: 90
        });
        
        const leftTieRod = new THREE.Mesh(tieRodGeometry, tieRodMaterial);
        leftTieRod.position.set(-7, 0, 0);
        leftTieRod.rotation.z = Math.PI / 2;
        
        const rightTieRod = new THREE.Mesh(tieRodGeometry, tieRodMaterial);
        rightTieRod.position.set(7, 0, 0);
        rightTieRod.rotation.z = Math.PI / 2;
        
        // Ball joints at tie rod ends
        const ballJointGeometry = new THREE.SphereGeometry(0.6, 12, 8);
        const ballJointMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x333333,
            shininess: 100
        });
        
        const leftBallJoint = new THREE.Mesh(ballJointGeometry, ballJointMaterial);
        leftBallJoint.position.set(-8.5, 0, 0);
        
        const rightBallJoint = new THREE.Mesh(ballJointGeometry, ballJointMaterial);
        rightBallJoint.position.set(8.5, 0, 0);
        
        // Mounting bushings
        for (let i = 0; i < 3; i++) {
            const bushingGeometry = new THREE.CylinderGeometry(0.8, 0.8, 0.6, 16);
            const bushingMaterial = new THREE.MeshPhongMaterial({ 
                color: 0x000000,
                shininess: 30
            });
            const bushing = new THREE.Mesh(bushingGeometry, bushingMaterial);
            bushing.position.set(-3 + (i * 3), -1.3, 0);
            bushing.rotation.x = Math.PI / 2;
            group.add(bushing);
        }
        
        // Power steering connections
        const psLineGeometry = new THREE.CylinderGeometry(0.15, 0.15, 1.5, 8);
        const psLineMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x8B0000,
            shininess: 60
        });
        
        // High pressure line
        const highPressureLine = new THREE.Mesh(psLineGeometry, psLineMaterial);
        highPressureLine.position.set(-2, 1.8, 1);
        highPressureLine.rotation.x = Math.PI / 4;
        
        // Return line
        const returnLine = new THREE.Mesh(psLineGeometry, psLineMaterial);
        returnLine.position.set(2, 1.8, 1);
        returnLine.rotation.x = Math.PI / 4;
        
        // Boot covers (dust boots)
        const bootGeometry = new THREE.CylinderGeometry(0.8, 1.2, 2, 12);
        const bootMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x222222,
            shininess: 20
        });
        
        const leftBoot = new THREE.Mesh(bootGeometry, bootMaterial);
        leftBoot.position.set(-5.5, 0, 0);
        leftBoot.rotation.z = Math.PI / 2;
        
        const rightBoot = new THREE.Mesh(bootGeometry, bootMaterial);
        rightBoot.position.set(5.5, 0, 0);
        rightBoot.rotation.z = Math.PI / 2;
        
        // Input shaft (connects to steering column)
        const inputShaftGeometry = new THREE.CylinderGeometry(0.4, 0.4, 1.5, 12);
        const inputShaft = new THREE.Mesh(inputShaftGeometry, rackMaterial);
        inputShaft.position.set(0, 3.2, 0);
        inputShaft.rotation.x = Math.PI / 2;
        
        group.add(housing);
        group.add(rack);
        group.add(pinionHousing);
        group.add(pinion);
        group.add(leftTieRod);
        group.add(rightTieRod);
        group.add(leftBallJoint);
        group.add(rightBallJoint);
        group.add(highPressureLine);
        group.add(returnLine);
        group.add(leftBoot);
        group.add(rightBoot);
        group.add(inputShaft);
        
        return group;
    }

    // ...existing code...
}

// Make it globally available
window.RealisticAutomotiveParts = RealisticAutomotiveParts;
