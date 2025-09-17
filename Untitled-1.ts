<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Thinking Animation</title>
    <style>
        body {
            margin: 0;
            padding: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            background: #0a0a0a;
            overflow: hidden;
        }

        .thinking-container {
            position: relative;
            width: 400px;
            height: 400px;
        }

        canvas {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
        }

        .nebula-bg {
            position: absolute;
            width: 100%;
            height: 100%;
            background: radial-gradient(ellipse at center, 
                rgba(139, 69, 19, 0.3) 0%,
                rgba(139, 69, 19, 0.2) 20%,
                rgba(75, 0, 130, 0.3) 50%,
                rgba(25, 25, 112, 0.4) 80%,
                rgba(0, 0, 0, 0.5) 100%);
            filter: blur(40px);
            animation: nebulaPulse 4s ease-in-out infinite;
        }

        @keyframes nebulaPulse {
            0%, 100% { opacity: 0.6; transform: scale(1); }
            50% { opacity: 1; transform: scale(1.1); }
        }

        .particles {
            position: absolute;
            width: 100%;
            height: 100%;
        }

        .particle {
            position: absolute;
            width: 2px;
            height: 2px;
            background: white;
            border-radius: 50%;
            opacity: 0;
            animation: twinkle 3s infinite;
        }

        @keyframes twinkle {
            0%, 100% { opacity: 0; }
            50% { opacity: 0.8; }
        }
    </style>
</head>
<body>
    <div class="thinking-container">
        <div class="nebula-bg"></div>
        <div class="particles" id="particles"></div>
        <canvas id="networkCanvas"></canvas>
    </div>

    <script>
        // Create starfield particles
        const particlesContainer = document.getElementById('particles');
        for (let i = 0; i < 50; i++) {
            const particle = document.createElement('div');
            particle.className = 'particle';
            particle.style.left = Math.random() * 100 + '%';
            particle.style.top = Math.random() * 100 + '%';
            particle.style.animationDelay = Math.random() * 3 + 's';
            particle.style.animationDuration = (2 + Math.random() * 2) + 's';
            particlesContainer.appendChild(particle);
        }

        // Network animation
        const canvas = document.getElementById('networkCanvas');
        const ctx = canvas.getContext('2d');
        
        canvas.width = 400;
        canvas.height = 400;

        class Node {
            constructor(x, y) {
                this.x = x;
                this.y = y;
                this.baseX = x;
                this.baseY = y;
                this.vx = 0;
                this.vy = 0;
                this.radius = 3 + Math.random() * 3;
                this.pulsePhase = Math.random() * Math.PI * 2;
                this.glowIntensity = 0.5 + Math.random() * 0.5;
            }

            update(time) {
                // Gentle floating motion
                this.x = this.baseX + Math.sin(time * 0.0005 + this.pulsePhase) * 5;
                this.y = this.baseY + Math.cos(time * 0.0007 + this.pulsePhase) * 5;
                
                // Pulsing glow
                this.glowIntensity = 0.5 + Math.sin(time * 0.002 + this.pulsePhase) * 0.3;
            }

            draw(ctx) {
                // Outer glow
                ctx.shadowBlur = 20;
                ctx.shadowColor = `rgba(255, 200, 150, ${this.glowIntensity})`;
                
                // Star point effect
                ctx.beginPath();
                ctx.strokeStyle = `rgba(255, 245, 220, ${this.glowIntensity})`;
                ctx.lineWidth = 1;
                
                // Draw cross/star
                const spread = this.radius * 3;
                ctx.moveTo(this.x - spread, this.y);
                ctx.lineTo(this.x + spread, this.y);
                ctx.moveTo(this.x, this.y - spread);
                ctx.lineTo(this.x, this.y + spread);
                ctx.stroke();
                
                // Draw diagonal lines for star effect
                const diagSpread = spread * 0.7;
                ctx.moveTo(this.x - diagSpread, this.y - diagSpread);
                ctx.lineTo(this.x + diagSpread, this.y + diagSpread);
                ctx.moveTo(this.x - diagSpread, this.y + diagSpread);
                ctx.lineTo(this.x + diagSpread, this.y - diagSpread);
                ctx.stroke();
                
                // Central bright point
                ctx.shadowBlur = 10;
                ctx.beginPath();
                ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
                ctx.fillStyle = `rgba(255, 255, 240, ${this.glowIntensity + 0.3})`;
                ctx.fill();
                
                ctx.shadowBlur = 0;
            }
        }

        class Connection {
            constructor(node1, node2) {
                this.node1 = node1;
                this.node2 = node2;
                this.pulseOffset = Math.random() * Math.PI * 2;
                this.activity = 0;
                this.targetActivity = 0;
            }

            update(time) {
                // Randomly activate connections
                if (Math.random() < 0.01) {
                    this.targetActivity = 0.3 + Math.random() * 0.7;
                }
                
                // Smooth transition to target activity
                this.activity += (this.targetActivity - this.activity) * 0.05;
                this.targetActivity *= 0.98; // Gradual decay
            }

            draw(ctx) {
                const opacity = 0.1 + this.activity * 0.5;
                
                if (opacity > 0.1) {
                    ctx.beginPath();
                    ctx.moveTo(this.node1.x, this.node1.y);
                    ctx.lineTo(this.node2.x, this.node2.y);
                    
                    // Create gradient along the line
                    const gradient = ctx.createLinearGradient(
                        this.node1.x, this.node1.y,
                        this.node2.x, this.node2.y
                    );
                    gradient.addColorStop(0, `rgba(255, 200, 150, ${opacity})`);
                    gradient.addColorStop(0.5, `rgba(255, 180, 120, ${opacity * 1.2})`);
                    gradient.addColorStop(1, `rgba(255, 200, 150, ${opacity})`);
                    
                    ctx.strokeStyle = gradient;
                    ctx.lineWidth = 1 + this.activity;
                    ctx.stroke();
                    
                    // Add traveling pulse effect when active
                    if (this.activity > 0.3) {
                        const progress = (time * 0.001 + this.pulseOffset) % 1;
                        const pulseX = this.node1.x + (this.node2.x - this.node1.x) * progress;
                        const pulseY = this.node1.y + (this.node2.y - this.node1.y) * progress;
                        
                        ctx.beginPath();
                        ctx.arc(pulseX, pulseY, 2, 0, Math.PI * 2);
                        ctx.fillStyle = `rgba(255, 255, 200, ${this.activity})`;
                        ctx.fill();
                    }
                }
            }
        }

        // Create network nodes in a rough cloud shape
        const nodes = [];
        const connections = [];
        
        // Generate nodes in an organic pattern
        const centerX = canvas.width / 2;
        const centerY = canvas.height / 2;
        
        // Create constellation pattern
        const nodePositions = [
            { x: 0, y: -0.8 },
            { x: 0.3, y: -0.6 },
            { x: -0.3, y: -0.5 },
            { x: 0.5, y: -0.3 },
            { x: -0.5, y: -0.2 },
            { x: 0.2, y: 0 },
            { x: -0.2, y: 0.1 },
            { x: 0, y: 0.2 },
            { x: 0.4, y: 0.3 },
            { x: -0.4, y: 0.4 },
            { x: 0.2, y: 0.5 },
            { x: -0.1, y: 0.6 },
            { x: 0.6, y: 0 },
            { x: -0.6, y: 0.1 },
            { x: 0.3, y: 0.8 },
            { x: -0.3, y: 0.7 }
        ];

        nodePositions.forEach(pos => {
            const x = centerX + pos.x * 120 + (Math.random() - 0.5) * 20;
            const y = centerY + pos.y * 120 + (Math.random() - 0.5) * 20;
            nodes.push(new Node(x, y));
        });

        // Create connections between nearby nodes
        for (let i = 0; i < nodes.length; i++) {
            for (let j = i + 1; j < nodes.length; j++) {
                const dx = nodes[i].x - nodes[j].x;
                const dy = nodes[i].y - nodes[j].y;
                const distance = Math.sqrt(dx * dx + dy * dy);
                
                if (distance < 100 && Math.random() < 0.6) {
                    connections.push(new Connection(nodes[i], nodes[j]));
                }
            }
        }

        // Animation loop
        function animate() {
            const time = Date.now();
            
            // Clear with slight trail effect
            ctx.fillStyle = 'rgba(0, 0, 0, 0.1)';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            // Update and draw connections
            connections.forEach(conn => {
                conn.update(time);
                conn.draw(ctx);
            });
            
            // Update and draw nodes
            nodes.forEach(node => {
                node.update(time);
                node.draw(ctx);
            });
            
            requestAnimationFrame(animate);
        }

        animate();
    </script>
</body>
</html>