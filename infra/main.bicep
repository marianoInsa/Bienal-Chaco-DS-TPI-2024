targetScope = 'resourceGroup'

@description('Azure region for all resources')
param location string = resourceGroup().location

@description('Azure region for Azure Database for MySQL Flexible Server')
param mysqlLocation string = location

@description('Name prefix for resources')
param prefix string = 'bienal'

@description('GitHub owner/org for OIDC subject')
param githubOwner string = 'marianoInsa'

@description('GitHub repository name for OIDC subject')
param githubRepo string = 'Bienal-Chaco-DS-TPI-2024'

@description('Full GHCR image reference for backend')
param backendImage string

@description('Full GHCR image reference for frontend')
param frontendImage string

@description('Administrator username for Azure Database for MySQL Flexible Server')
param mysqlAdminUser string = 'bienaladmin'

@secure()
@description('Administrator password for Azure Database for MySQL Flexible Server')
param mysqlAdminPassword string

@description('MySQL database name')
param mysqlDatabaseName string = 'bienaldb'

@secure()
@description('JWT signing secret shared between backend and frontend middleware')
param secretKey string

@secure()
@description('JWT signing secret for dynamic QR voting tokens')
param secretKeyQr string

@secure()
@description('NextAuth secret')
param nextAuthSecret string

@secure()
@description('Cloudinary cloud name')
param cloudinaryCloudName string

@secure()
@description('Cloudinary API key')
param cloudinaryApiKey string

@secure()
@description('Cloudinary API secret')
param cloudinaryApiSecret string

@description('Whether backend runs SQL migrations on startup')
param runMigrations string = 'false'

@description('Whether backend runs seed scripts on startup')
param runSeeds string = 'false'

@description('Minimum backend replicas')
param backendMinReplicas int = 0

@description('Maximum backend replicas')
param backendMaxReplicas int = 2

@description('Minimum frontend replicas')
param frontendMinReplicas int = 0

@description('Maximum frontend replicas')
param frontendMaxReplicas int = 2

resource logWorkspace 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: '${prefix}-logs'
  location: location
  properties: {
    sku: {
      name: 'PerGB2018'
    }
    retentionInDays: 30
  }
}

resource managedEnv 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: '${prefix}-env'
  location: location
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: logWorkspace.properties.customerId
        sharedKey: logWorkspace.listKeys().primarySharedKey
      }
    }
    workloadProfiles: [
      {
        name: 'Consumption'
        workloadProfileType: 'Consumption'
      }
    ]
  }
}

resource ghaIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: '${prefix}-gha-oidc'
  location: location
}

resource ficMain 'Microsoft.ManagedIdentity/userAssignedIdentities/federatedIdentityCredentials@2023-01-31' = {
  parent: ghaIdentity
  name: 'github-main'
  properties: {
    issuer: 'https://token.actions.githubusercontent.com'
    subject: 'repo:${githubOwner}/${githubRepo}:ref:refs/heads/main'
    audiences: [
      'api://AzureADTokenExchange'
    ]
  }
}

resource ficProduction 'Microsoft.ManagedIdentity/userAssignedIdentities/federatedIdentityCredentials@2023-01-31' = {
  parent: ghaIdentity
  name: 'github-env-production'
  dependsOn: [
    ficMain
  ]
  properties: {
    issuer: 'https://token.actions.githubusercontent.com'
    subject: 'repo:${githubOwner}/${githubRepo}:environment:Production'
    audiences: [
      'api://AzureADTokenExchange'
    ]
  }
}

var contributorRoleDefinitionId = subscriptionResourceId(
  'Microsoft.Authorization/roleDefinitions',
  'b24988ac-6180-42a0-ab88-20f7382dd24c'
)

resource ghaContributor 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(resourceGroup().id, ghaIdentity.id, 'contributor')
  properties: {
    roleDefinitionId: contributorRoleDefinitionId
    principalId: ghaIdentity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

resource mysqlServer 'Microsoft.DBforMySQL/flexibleServers@2023-12-30' = {
  name: '${prefix}-mysql-${uniqueString(resourceGroup().id)}'
  location: mysqlLocation
  sku: {
    name: 'Standard_B1ms'
    tier: 'Burstable'
  }
  properties: {
    version: '8.4'
    administratorLogin: mysqlAdminUser
    administratorLoginPassword: mysqlAdminPassword
    storage: {
      storageSizeGB: 20
      autoGrow: 'Enabled'
    }
    backup: {
      backupRetentionDays: 7
      geoRedundantBackup: 'Disabled'
    }
    highAvailability: {
      mode: 'Disabled'
    }
  }
}

resource mysqlDatabase 'Microsoft.DBforMySQL/flexibleServers/databases@2023-12-30' = {
  parent: mysqlServer
  name: mysqlDatabaseName
  properties: {
    charset: 'utf8mb4'
    collation: 'utf8mb4_unicode_ci'
  }
}

resource mysqlTriggerParam 'Microsoft.DBforMySQL/flexibleServers/configurations@2023-12-30' = {
  parent: mysqlServer
  name: 'log_bin_trust_function_creators'
  properties: {
    value: 'ON'
    source: 'user-override'
  }
}

resource mysqlAllowAzure 'Microsoft.DBforMySQL/flexibleServers/firewallRules@2023-12-30' = {
  parent: mysqlServer
  name: 'AllowAllWindowsAzureIps'
  properties: {
    startIpAddress: '0.0.0.0'
    endIpAddress: '0.0.0.0'
  }
}

resource backendApp 'Microsoft.App/containerApps@2024-03-01' = {
  name: '${prefix}-backend'
  location: location
  dependsOn: [
    mysqlDatabase
    mysqlTriggerParam
    mysqlAllowAzure
  ]
  properties: {
    managedEnvironmentId: managedEnv.id
    workloadProfileName: 'Consumption'
    configuration: {
      activeRevisionsMode: 'Single'
      ingress: {
        external: true
        targetPort: 8000
        transport: 'http'
        allowInsecure: false
      }
      secrets: [
        {
          name: 'db-password'
          value: mysqlAdminPassword
        }
        {
          name: 'secret-key'
          value: secretKey
        }
        {
          name: 'secret-key-qr'
          value: secretKeyQr
        }
        {
          name: 'cloudinary-cloud-name'
          value: cloudinaryCloudName
        }
        {
          name: 'cloudinary-api-key'
          value: cloudinaryApiKey
        }
        {
          name: 'cloudinary-api-secret'
          value: cloudinaryApiSecret
        }
      ]
    }
    template: {
      containers: [
        {
          name: 'backend'
          image: backendImage
          resources: {
            cpu: json('0.25')
            memory: '0.5Gi'
          }
          env: [
            {
              name: 'APP_ENV'
              value: 'production'
            }
            {
              name: 'RUN_MIGRATIONS'
              value: runMigrations
            }
            {
              name: 'RUN_SEEDS'
              value: runSeeds
            }
            {
              name: 'CORS_ORIGINS'
              value: 'https://${prefix}-frontend.${managedEnv.properties.defaultDomain}'
            }
            {
              name: 'DB_HOST'
              value: mysqlServer.properties.fullyQualifiedDomainName
            }
            {
              name: 'DB_PORT'
              value: '3306'
            }
            {
              name: 'DB_NAME'
              value: mysqlDatabaseName
            }
            {
              name: 'DB_USER'
              value: mysqlAdminUser
            }
            {
              name: 'DB_PASSWORD'
              secretRef: 'db-password'
            }
            {
              name: 'DB_SSL'
              value: 'true'
            }
            {
              name: 'ALGORITHM'
              value: 'HS256'
            }
            {
              name: 'ACCESS_TOKEN_EXPIRE_MINUTES'
              value: '60'
            }
            {
              name: 'SECRET_KEY'
              secretRef: 'secret-key'
            }
            {
              name: 'SECRET_KEY_QR'
              secretRef: 'secret-key-qr'
            }
            {
              name: 'CLOUDINARY_CLOUD_NAME'
              secretRef: 'cloudinary-cloud-name'
            }
            {
              name: 'CLOUDINARY_API_KEY'
              secretRef: 'cloudinary-api-key'
            }
            {
              name: 'CLOUDINARY_API_SECRET'
              secretRef: 'cloudinary-api-secret'
            }
          ]
          probes: [
            {
              type: 'Startup'
              httpGet: {
                path: '/health'
                port: 8000
              }
              initialDelaySeconds: 10
              periodSeconds: 10
              failureThreshold: 24
            }
            {
              type: 'Readiness'
              httpGet: {
                path: '/health'
                port: 8000
              }
              initialDelaySeconds: 5
              periodSeconds: 10
              failureThreshold: 6
            }
            {
              type: 'Liveness'
              httpGet: {
                path: '/health'
                port: 8000
              }
              initialDelaySeconds: 15
              periodSeconds: 30
              failureThreshold: 3
            }
          ]
        }
      ]
      scale: {
        minReplicas: backendMinReplicas
        maxReplicas: backendMaxReplicas
      }
    }
  }
}

resource frontendApp 'Microsoft.App/containerApps@2024-03-01' = {
  name: '${prefix}-frontend'
  location: location
  properties: {
    managedEnvironmentId: managedEnv.id
    workloadProfileName: 'Consumption'
    configuration: {
      activeRevisionsMode: 'Single'
      ingress: {
        external: true
        targetPort: 3010
        transport: 'http'
        allowInsecure: false
      }
      secrets: [
        {
          name: 'secret-key'
          value: secretKey
        }
        {
          name: 'nextauth-secret'
          value: nextAuthSecret
        }
      ]
    }
    template: {
      containers: [
        {
          name: 'frontend'
          image: frontendImage
          resources: {
            cpu: json('0.25')
            memory: '0.5Gi'
          }
          env: [
            {
              name: 'PORT'
              value: '3010'
            }
            {
              name: 'HOSTNAME'
              value: '0.0.0.0'
            }
            {
              name: 'API_URL'
              value: 'https://${backendApp.properties.configuration.ingress.fqdn}'
            }
            {
              name: 'NEXTAUTH_URL'
              value: 'https://${prefix}-frontend.${managedEnv.properties.defaultDomain}'
            }
            {
              name: 'SECRET_KEY'
              secretRef: 'secret-key'
            }
            {
              name: 'SECRET'
              secretRef: 'nextauth-secret'
            }
          ]
          probes: [
            {
              type: 'Startup'
              httpGet: {
                path: '/health'
                port: 8000
              }
              initialDelaySeconds: 10
              periodSeconds: 10
              failureThreshold: 24
            }
            {
              type: 'Readiness'
              httpGet: {
                path: '/login'
                port: 3010
              }
              initialDelaySeconds: 5
              periodSeconds: 10
              failureThreshold: 6
            }
            {
              type: 'Liveness'
              httpGet: {
                path: '/login'
                port: 3010
              }
              initialDelaySeconds: 15
              periodSeconds: 30
              failureThreshold: 3
            }
          ]
        }
      ]
      scale: {
        minReplicas: frontendMinReplicas
        maxReplicas: frontendMaxReplicas
      }
    }
  }
}

output frontendUrl string = 'https://${frontendApp.properties.configuration.ingress.fqdn}'
output backendUrl string = 'https://${backendApp.properties.configuration.ingress.fqdn}'
output mysqlFqdn string = mysqlServer.properties.fullyQualifiedDomainName
output oidcClientId string = ghaIdentity.properties.clientId
output oidcPrincipalId string = ghaIdentity.properties.principalId
output environmentName string = managedEnv.name
