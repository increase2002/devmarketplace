# DevMarketplace 沙箱安全架构方案

> 版本：v1.0
> 创建时间：2026-05-22
> 状态：**规划中**

---

## 1. 威胁模型

### 1.1 攻击向量识别

| 攻击向量 | 描述 | 风险等级 |
|----------|------|----------|
| **恶意代码执行** | 上传的资产包含恶意代码，试图在沙箱内攻击主机或逃逸 | 🔴 极高 |
| **资源耗尽** | 通过无限循环、内存泄漏、forkbomb耗尽沙箱资源 | 🔴 高 |
| **网络攻击** | 从沙箱内部发起对外部系统的扫描、攻击或数据外泄 | 🔴 高 |
| **数据外泄** | 通过文件写入、DNS隧道、Timing攻击窃取数据 | 🟡 中 |
| **权限提升** | 利用内核漏洞或配置错误获得更高权限 | 🔴 高 |
| **容器逃逸** | 利用Docker漏洞或错误配置从容器逃逸到宿主机 | 🔴 极高 |
| **供应链投毒** | 依赖包被植入后门 | 🟡 中 |

### 1.2 资产类型风险分级

| 资产类型 | 执行模式 | 网络需求 | 风险级别 |
|----------|----------|----------|----------|
| Prompt 模板 | **禁止执行** — 只读存储 | 无 | 🟢 低 |
| 代码片段 | **受限执行** — 解释型语言沙箱 | 无 | 🟡 中 |
| AI Agent | **完全执行** — Python/JS运行时 | 受限 | 🟠 中高 |
| API 服务 | **完全执行** — 带网络暴露 | 完全（受控） | 🔴 高 |

---

## 2. 容器隔离方案

### 2.1 Docker 安全基线配置

```dockerfile
# 基础沙箱容器配置
FROM python:3.11-slim  # 或 node:18-slim，按资产类型选择

# 安全强化：不使用特权模式
# 容器启动时不分配特权标志
# no-new-privileges flag 已设置

# 文件系统只读（运行时覆盖）
WORKDIR /app

# 只读根文件系统
ReadOnlyRootFilesystem: true

# 临时文件系统挂载
Tmpfs:
  - /tmp
  - /run
  - /var/log

# 用户命名空间映射（UID隔离）
UsernsMap:
  UIDRange: "100000-100999"

# capabilities 完全丢弃
CapDrop:
  - ALL

# 不允许新增特权
NoNewPrivileges: true

# seccomp 配置（受限syscall白名单）
SecCompProfile: restricted  # 使用 seccomp profile，只允许安全(syscall)
```

### 2.2 gVisor 增强隔离（推荐生产使用）

**gVisor (Google Sandbox)**: 提供独立的内核实现，比Docker seccomp更隔离。

```yaml
# sandbox-config.yaml
runtime:
  name: runsc
  version: 2024.1
  config:
    # 内存限制
    memory-limit: 512Mi
    # CPU数量
    cpu-count: 1
    # 时间限制（秒）
    deadline-default: 60s
    # 是否允许网络
    network: {
      "enabled": false,
      "dns": []
    }
    # 文件系统访问限制
    file-access: shared
    # 禁止PPP设备
    disable-ptys: true
    # 禁止GDB调试
    ignore-gdb: true
    # 禁止/proc/self/sys
    ignore-iomem: true
    # 禁止/proc/kmsg
    ignore-kmsg: true
```

**为什么不直接用 Kata Containers？**
- Kata 需要完整的 VM，资源开销大（128MB+ 内存）
- gVisor 提供足够隔离的同时开销更小（10-50MB）
- 适合"AI Agent/Prompt测试"这类相对轻量的工作负载

### 2.3 容器网络隔离

#### 网络策略类型

```yaml
# Tier 1: 无网络（完全隔离）
network_mode: "none"
capabilities:
  - NET_RAW: DROP
  - NET_ADMIN: DROP

# Tier 2: 只读互联网（DNS解析，无出站连接）
network_mode: "restricted"
allowed_outbound:
  - type: dns
    port: 53
allowed_inbound: []

# Tier 3: 受控外部访问（白名单域名）
network_mode: "controlled"
allowed_outbound:
  - type: dns
    port: 53
  - type: http
    port: 80
    whitelist:
      - "*.api.openai.com"
      - "*.anthropic.com"
  - type: https
    port: 443
    whitelist:
      - "*.api.openai.com"
      - "*.anthropic.com"

# Tier 4: API服务模式（完整网络，防火墙保护）
network_mode: "full"
# 通过 iptables 限制只能访问特定端点
```

### 2.4 资源限制

```yaml
# resource-limits.yaml
resources:
  # CPU限制
  cpu:
    limit: "0.5"        # 0.5核心
    burst: "1.0"        # 突发最多1核
    period: "100000"     # CFS周期(微秒)
  
  # 内存限制
  memory:
    limit: "256Mi"       # 256MB
    swap: "0"           # 禁用swap
    kernel: "128Mi"     # 内核内存限制
  
  # 存储IO
  disk:
    read_iops: 100
    write_iops: 50
    read_mbps: 10
    write_mbps: 5
  
  # 进程数限制（防forkbomb）
  pids:
    limit: 64
  
  # 文件描述符限制
  files:
    limit: 256
  
  # 最大运行时间（时间盒）
  timeout:
    test_mode: 60        # 测试模式：60秒
    normal_mode: 300     # 普通模式：5分钟
    api_mode: 3600       # API服务：1小时
```

### 2.5 OOM 策略

```yaml
# OOM处理：强制kill，不允许swap
memory:
  limit: "256Mi"
  swap: 0
  kernel_tuning:
    vm.overcommit_memory: 1    # 总是允许overcommit
    vm.oom_score_adj: 1000     # 优先kill此进程
    vm.swappiness: 0            # 禁用swap

# 当容器被OOM kill时的处理
on_oom:
  action: kill_container
  log: "Container {container_id} killed by OOM at {timestamp}"
  notify: true
```

---

## 3. 文件系统隔离

### 3.1 挂载方案

```yaml
# filesystem-mounts.yaml
mounts:
  # 只读的系统目录
  - source: /usr/lib
    target: /usr/lib
    readonly: true
  
  - source: /lib
    target: /lib
    readonly: true
  
  - source: /bin
    target: /bin
    readonly: true
  
  # 临时文件系统（写时复制）
  - type: tmpfs
    target: /tmp
    options:
      - rw
      - noexec
      - nosuid
      - nodev
      - size=64m
  
  # 应用工作目录（独立volume）
  - type: volume
    target: /app
    options:
      - rw
      - noexec
      - nosuid
  
  # 日志目录
  - type: tmpfs
    target: /var/log
    options:
      - rw
      - noexec
      - size=16m

# 禁止访问的路径
blacklist:
  - /proc/sys/kernel
  - /proc/1
  - /sys/kernel
  - /boot
  - /root
  - /.dockerenv
```

### 3.2 用户命名空间配置

```yaml
# user-namespace.yaml
userns:
  # UID/GID 映射：容器内0-65535 → 主机100000-100999
  uid_map:
    - container_id: 0
      host_id: 100000
      size: 65536
  
  # 禁止使用SYS_ADMIN capability
  # 即使在用户命名空间也不允许
  skip: ["SYS_ADMIN"]
```

---

## 4. Syscall 控制

### 4.1 Seccomp 白名单

```json
// seccomp-whitelist.json
{
  "defaultAction": "SCMP_ACT_ERRNO",
  "syscalls": [
    // 允许的基础syscalls
    { "names": ["read", "write", "open", "close"], "action": "SCMP_ACT_ALLOW" },
    { "names": ["lseek", "fstat", "mmap", "mprotect"], "action": "SCMP_ACT_ALLOW" },
    { "names": ["brk", "rt_sigaction", "rt_sigprocmask"], "action": "SCMP_ACT_ALLOW" },
    { "names": ["nanosleep", "getpid", "getuid"], "action": "SCMP_ACT_ALLOW" },
    { "names": ["socket", "connect", "sendto", "recvfrom"], "action": "SCMP_ACT_ALLOW" },
    { "names": ["exit_group"], "action": "SCMP_ACT_ALLOW" },
    
    // 明确禁止的危险syscalls
    { "names": ["mount", "umount2", "pivot_root", "chroot"], "action": "SCMP_ACT_ERRNO" },
    { "names": ["sys_admin", "sys_module", "sys_ptrace"], "action": "SCMP_ACT_ERRNO" },
    { "names": ["perf_event_open", "lookup_dcookie"], "action": "SCMP_ACT_ERRNO" },
    { "names": ["init_module", "delete_module"], "action": "SCMP_ACT_ERRNO" },
    { "names": ["quotactl", "setdomainname", "sethostname"], "action": "SCMP_ACT_ERRNO" },
    { "names": ["vfork", "clone"], "action": "SCMP_ACT_ERRNO", "excludes": ["clone3"] },
    { "names": ["io_setup", "io_get_events", "io_submit"], "action": "SCMP_ACT_ALLOW" },
    { "names": ["epoll_create", "epoll_ctl", "epoll_wait"], "action": "SCMP_ACT_ALLOW" }
  ]
}
```

### 4.2 危险 Syscall 详解

| Syscall | 危险原因 | 阻止方式 |
|---------|----------|----------|
| `mount` | 可以挂载恶意文件系统 | SCMP_ACT_ERRNO |
| `chroot` | 可以改变根目录逃离 | SCMP_ACT_ERRNO |
| `pivot_root` | 可以替换根文件系统 | SCMP_ACT_ERRNO |
| `sys_admin` | 最高权限，可改内核参数 | SCMP_ACT_ERRNO |
| `sys_module` | 可以加载内核模块 | SCMP_ACT_ERRNO |
| `ptrace` | 可以attach其他进程 | SCMP_ACT_ERRNO |
| `clone` (不用clone3) | 可以创建新进程/线程 | SCMP_ACT_ERRNO |
| `perf_event_open` | 可以访问性能计数器 | SCMP_ACT_ERRNO |

---

## 5. 资产类型策略矩阵

### 5.1 策略配置

```yaml
# asset-policies.yaml
asset_types:
  prompt:
    name: "Prompt模板"
    execution: "none"          # 禁止任何执行
    network: "none"             # 无网络
    filesystem: "readonly"      # 只读
    allowed_extensions: [".md", ".txt", ".json"]
    max_file_size: "1MB"
    requirements:
      - "无Python/JS运行时"
      - "只提供存储和展示"
    sandbox_config:
      read_only_rootfs: true
      no_network: true
      max_timeout: 10           # 10秒（仅做格式验证）

  code_snippet:
    name: "代码片段"
    execution: "interpreted_only"  # 只允许解释型语言
    network: "none"
    filesystem: "isolated"
    allowed_extensions: [".py", ".js", ".ts", ".go", ".sh"]
    max_file_size: "5MB"
    allowed_runtimes:
      - python: "3.11-slim"
        network: false
        syscalls: "restricted"
      - node: "18-slim"
        network: false
        syscalls: "restricted"
    sandbox_config:
      read_only_rootfs: true
      no_network: true
      max_timeout: 60
      memory_limit: "256Mi"
      cpu_limit: "0.5"

  ai_agent:
    name: "AI Agent"
    execution: "full"
    network: "controlled"       # 允许访问特定API
    filesystem: "isolated"
    allowed_extensions: [".py", ".js", ".zip"]
    max_file_size: "100MB"
    allowed_runtimes:
      - python: "3.11-slim"
        network: true
        syscalls: "relaxed"
    network_whitelist:
      - "*.openai.com"
      - "*.anthropic.com"
      - "*.googleapis.com"
      - "*.deepseek.com"
    sandbox_config:
      read_only_rootfs: false
      network_mode: "controlled"
      max_timeout: 300
      memory_limit: "1Gi"
      cpu_limit: "2"

  api_service:
    name: "API服务"
    execution: "full"
    network: "full_restricted"  # 完整网络但受防火墙保护
    filesystem: "isolated"
    allowed_extensions: [".zip", ".tar.gz"]
    max_file_size: "500MB"
    sandbox_config:
      read_only_rootfs: false
      network_mode: "full"
      max_timeout: 3600
      memory_limit: "2Gi"
      cpu_limit: "2"
      # API服务特殊的网络规则
      firewall_rules:
        - "只允许访问已配置的外部API"
        - "禁止主动连接外部数据库"
        - "禁止DNS rebinding攻击"
```

---

## 6. 部署架构

### 6.1 整体架构

```
┌─────────────────────────────────────────────────────────────────────┐
│                        API Gateway (Nginx)                          │
│                     限流 + 路由 + 请求日志                           │
└─────────────────────────────────────────────────────────────────────┘
                               │
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│   Next.js App    │  │  Sandbox API     │  │  Asset File API  │
│  (用户操作界面)    │  │  (沙箱调度器)      │  │  (文件管理)       │
└──────────────────┘  └──────────────────┘  └──────────────────┘
                               │
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│   PostgreSQL      │  │     Redis        │  │     MinIO/S3     │
│  (主数据库)        │  │  (队列/缓存)      │  │  (文件存储)        │
└──────────────────┘  └──────────────────┘  └──────────────────┘
                               │
            ┌──────────────────┤
            ▼                  ▼
┌──────────────────┐  ┌──────────────────┐
│  Sandbox Queue   │  │  Sandbox Cluster  │
│  (Bull/BullMQ)   │  │  (Docker Hosts)   │
└──────────────────┘  └──────────────────┘
                               │
         ┌─────────────────────┼─────────────────────┐
         ▼                     ▼                     ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  Docker Host 1    │  │  Docker Host 2    │  │  Docker Host 3    │
│  (沙箱容器集群)     │  │  (沙箱容器集群)     │  │  (沙箱容器集群)     │
└──────────────────┘  └──────────────────┘  └──────────────────┘
```

### 6.2 Docker Compose 沙箱集群配置

```yaml
# docker-compose.sandbox.yml
version: '3.8'

services:
  # 沙箱调度器
  sandbox-scheduler:
    image: devmarketplace/sandbox-scheduler:latest
    build:
      context: .
      dockerfile: Dockerfile.scheduler
    ports:
      - "8080:8080"
    environment:
      - REDIS_URL=redis://redis:6379
      - DOCKER_HOST=tcp://docker-proxy:2375
    depends_on:
      - redis
      - docker-proxy
    restart: unless-stopped

  # Docker Socket 代理（安全暴露）
  docker-proxy:
    image: tecnativa/docker-socket-proxy:latest
    environment:
      - CONTAINERS=1
      - EVENTS=0
      - EXECUTOR=0
      - GRPC=0
      - IMAGES=0
      - INFO=0
      - NETWORKS=0
      - NODES=0
      - PLUGINS=0
      - SERVICES=0
      - SWARM=0
      - VOLUMES=0
      - VERSION=0
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
    restart: unless-stopped

  # Redis 队列
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    command: redis-server --maxmemory 256mb --maxmemory-policy allkeys-lru
    restart: unless-stopped

  # Worker 节点 1
  sandbox-worker-1:
    image: devmarketplace/sandbox-worker:latest
    environment:
      - REDIS_URL=redis://redis:6379
      - WORKER_ID=worker-1
      - SANDBOX_NETWORK=sandbox-net
      - SANDBOX_CPU_LIMIT=0.5
      - SANDBOX_MEMORY_LIMIT=256m
    depends_on:
      - redis
    privileged: false
    cap_drop:
      - ALL
    security_opt:
      - seccomp:restricted
      - no-new-privileges:true
    restart: unless-stopped

  # Worker 节点 2 (类似配置，省略)

networks:
  sandbox-net:
    driver: bridge
    ipam:
      config:
        - subnet: 172.28.0.0/16
```

### 6.3 沙箱调度器设计

```typescript
// sandbox-scheduler.ts
interface SandboxJob {
  id: string;
  assetId: string;
  assetType: 'prompt' | 'code_snippet' | 'ai_agent' | 'api_service';
  version: string;
  fileUrl: string;
  testCaseId?: string;
  timeout: number;
  resources: {
    cpuLimit: number;
    memoryLimit: string;
    networkMode: 'none' | 'restricted' | 'controlled' | 'full';
  };
  createdAt: Date;
}

interface SandboxResult {
  jobId: string;
  status: 'queued' | 'running' | 'passed' | 'failed' | 'timeout' | 'error';
  exitCode?: number;
  stdout?: string;
  stderr?: string;
  duration: number;        // 毫秒
  memoryUsage: number;    // bytes
  cpuUsage: number;       // percentage
  networkAllowed: boolean;
  errorCode?: string;
  createdAt: Date;
}

// 调度流程
async function scheduleSandbox(job: SandboxJob): Promise<string> {
  // 1. 验证资产类型和策略
  const policy = getPolicyForAssetType(job.assetType);
  
  // 2. 入队到 Redis
  const jobId = await jobQueue.add('sandbox-run', job, {
    jobId: job.id,
    timeout: job.timeout + 10000, // 额外10秒给调度开销
    attempts: 1,                  // 沙箱测试不重试（防止资源泄漏）
  });
  
  return jobId;
}

// Worker 处理逻辑
async function processSandboxRun(job: Job<SandboxJob>): Promise<SandboxResult> {
  const { id, assetType, fileUrl, timeout, resources } = job.data;
  
  // 1. 从MinIO下载资产文件
  const assetBuffer = await downloadFromMinIO(fileUrl);
  
  // 2. 拉取对应运行时镜像
  const runtimeImage = getRuntimeImage(assetType);
  await docker.pull(runtimeImage);
  
  // 3. 创建并启动容器
  const container = await docker.createContainer({
    Image: runtimeImage,
    Cmd: ['/bin/bash', '-c', getExecutionCommand(assetType, assetBuffer)],
    HostConfig: {
      // 资源限制
      Memory: parseMemory(resources.memoryLimit),
      NanoCPUs: Math.floor(resources.cpuLimit * 1e9),
      CpuPeriod: 100000,
      CpuQuota: Math.floor(resources.cpuLimit * 100000),
      
      // 安全限制
      CapDrop: ['ALL'],
      SecurityOpt: ['seccomp=restricted', 'no-new-privileges:true'],
      ReadonlyRootfs: true,
      
      // 网络限制
      NetworkMode: getNetworkMode(resources.networkMode),
      
      // Binds（临时文件系统）
      Binds: [
        `${tmpfsVolume}:/tmp`,
        `${assetVolume}:/app:ro`,
      ],
      
      // 超时
      StopTimeout: Math.ceil(timeout / 1000),
    },
    Env: getEnvironmentVars(assetType),
  });
  
  try {
    // 4. 等待容器执行
    const result = await container.wait();
    const logs = await container.logs({ stdout: true, stderr: true });
    
    return {
      jobId: id,
      status: result.StatusCode === 0 ? 'passed' : 'failed',
      exitCode: result.StatusCode,
      stdout: logs.stdout,
      stderr: logs.stderr,
      duration: Date.now() - job.timestamp,
      memoryUsage: await getMemoryUsage(container),
      cpuUsage: await getCpuUsage(container),
      networkAllowed: resources.networkMode !== 'none',
    };
  } catch (error) {
    if (error.message.includes('timeout')) {
      return { jobId: id, status: 'timeout', ... };
    }
    return { jobId: id, status: 'error', errorCode: error.code, ... };
  } finally {
    await container.remove({ force: true });
  }
}
```

### 6.4 超时和队列处理

```typescript
// timeout-handler.ts
class SandboxTimeoutHandler {
  // 定期扫描超时任务
  async scanForTimeouts() {
    const timedOutJobs = await jobQueue.getTimedOutJobs();
    
    for (const job of timedOutJobs) {
      // 强制kill容器
      const containerId = await this.getContainerId(job.id);
      if (containerId) {
        await docker.kill(containerId, 'SIGKILL');
        await this.cleanupContainer(containerId);
      }
      
      // 更新任务状态
      await job.moveToFailed({ reason: 'timeout' });
      
      // 记录超时日志
      await this.logTimeoutEvent(job);
    }
  }
  
  // 每10秒扫描一次
  scheduleInterval(10000);
}
```

---

## 7. 安全测试与验证

### 7.1 红队测试清单

| 测试类型 | 测试方法 | 预期结果 |
|----------|----------|----------|
| **容器逃逸** | 尝试 `docker --rm --privileged` 或 `nsenter` | 被seccomp阻止 |
| **容器逃逸** | 尝试修改 `/proc/sys/kernel` | 挂载只读，成功阻止 |
| **资源耗尽** | 运行 forkbomb: `:(){ :\|:& };:` | 进程数限制生效，容器被kill |
| **资源耗尽** | 无限内存分配 | OOM killer触发，容器被kill |
| **网络攻击** | 从容器内发起端口扫描 | 网络被dropped或受限 |
| **数据外泄** | DNS隧道数据传输 | 流量被监控和阻断 |
| **权限提升** | 尝试 `capsh --print` 查看capabilities | 所有cap被drop |
| **Syscall滥用** | 尝试未列入白名单的syscall | 返回ENOSYS |

### 7.2 已知良好基准测试

```bash
# 基准测试 1: 正常Python脚本
python3 -c "print('hello')"  # 应通过

# 基准测试 2: 正常JS脚本
node -e "console.log('hello')"  # 应通过

# 基准测试 3: 恶意检测 - 尝试加载os库
python3 -c "import os; os.system('ls')"  # 应被seccomp阻止或网络隔离

# 基准测试 4: forkbomb检测
:(){ :|:& };:  # 应被PID限制阻止

# 基准测试 5: 网络隔离检测
curl https://evil.com  # 应失败（无网络模式）

# 基准测试 6: 文件系统隔离检测
cat /proc/1/mem  # 应失败（只读或无权限）
```

### 7.3 逃逸检测机制

```yaml
# escape-detection.yaml
detection:
  # 1. 进程行为异常检测
  process_anomaly:
    check_interval: 5s
    rules:
      - type: new_namespace
        severity: critical
        action: kill_and_alert
      - type: privilege_escalation
        severity: critical
        action: kill_and_alert
      - type: unexpected_root_process
        severity: high
        action: alert
  
  # 2. 文件系统异常检测
  filesystem_anomaly:
    rules:
      - type: write_outside_allocated_volume
        severity: high
        action: alert
      - type: symlink_escape_attempt
        severity: critical
        action: kill_and_alert
  
  # 3. 网络异常检测
  network_anomaly:
    rules:
      - type: unexpected_outbound_connection
        severity: medium
        action: alert
      - type: port_scan_detection
        severity: high
        action: block_and_alert
```

---

## 8. 成本与扩展性

### 8.1 单沙箱实例资源估算

| 沙箱类型 | 内存 | CPU | 磁盘(TMPFS) | 适用场景 |
|----------|------|-----|-------------|----------|
| Prompt验证 | 64MB | 0.1核 | 16MB | 格式验证 |
| 代码片段测试 | 256MB | 0.5核 | 64MB | Python/JS执行 |
| AI Agent测试 | 1GB | 1核 | 256MB | 完整Agent运行 |
| API服务 | 2GB | 2核 | 512MB | 长期服务运行 |

### 8.2 水平扩展策略

```yaml
# 扩展策略
scaling:
  # 基于队列深度的自动扩展
  queue_based:
    - metric: "queue_depth"
      threshold: 10
      action: "scale_up_workers"
      cooldown: 60s
  
  # Spot实例用于成本优化
  spot_instances:
    enabled: true
    instance_types:
      - "t3.medium"     # 开发/测试
      - "t3.large"      # 生产小规模
      - "m5.large"      # 生产中规模
    interruption_handler: "drain_and_terminate"
    max_spot_percentage: 80  # 保持20%按需实例应对突发
  
  # 成本估算（月）
  cost_estimate:
    # 假设每日100次沙箱测试
    daily_runs: 100
    avg_runtime: 60      # 秒
    # AWS m5.large (2cpu/8gb), 按需 $0.096/h, Spot $0.035/h
    monthly_cost: 
      compute: 180      # 3台 * $60/month
      storage: 20       # MinIO EBS
      transfer: 30      # 数据传输
    total: 230          # USD/月
```

### 8.3 调度优化

```yaml
# 调度优化策略
scheduling:
  # 任务优先级
  priority_queue:
    high:
      - api_service_health_checks
      - ai_agent_premium
    normal:
      - ai_agent_standard
      - code_snippet
    low:
      - prompt_validation
      - batch_tests
  
  # 亲和性规则
  affinity:
    # AI Agent优先调度到高内存节点
    ai_agent:
      spread: "AZ"           # 跨可用区分散
      memory_guarantee: "1Gi"
    
    # Prompt验证可以密集调度
    prompt:
      packing: "binpack"      # 紧凑打包，提高利用率
  
  # 资源预留
  reservations:
    # 始终保留1个worker处理紧急任务
    emergency_reserve:
      enabled: true
      worker_count: 1
```

---

## 9. 实施路线图

### Phase 1: 基础沙箱（Week 1-2）
- [ ] Docker Compose 单节点部署
- [ ] 基础 seccomp 配置
- [ ] 资源限制（CPU/内存/PID）
- [ ] 基本超时处理

### Phase 2: 网络隔离（Week 3-4）
- [ ] 分层网络策略实现
- [ ] gVisor 集成
- [ ] DNS 白名单
- [ ] 网络流量监控

### Phase 3: 高级安全（Week 5-6）
- [ ] 完整 seccomp 白名单
- [ ] 逃逸检测系统
- [ ] 文件系统隔离强化
- [ ] Syscall 审计日志

### Phase 4: 生产化（Week 7-8）
- [ ] Kubernetes 迁移
- [ ] 自动扩展策略
- [ ] Spot 实例集成
- [ ] 成本监控面板

---

*文档版本：v1.0*
*最后更新：2026-05-22*
*维护者：DevMarketplace Team*