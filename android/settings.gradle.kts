pluginManagement {
    repositories {
        google {
            content {
                includeGroupByRegex("com\\.android.*")
                includeGroupByRegex("com\\.google.*")
                includeGroupByRegex("androidx.*")
            }
        }
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "UPlants"
include(":app")
include(":core")
include(":feature:auth")
include(":feature:feed")
include(":feature:post")
include(":feature:publish")
include(":feature:profile")
include(":feature:search")
include(":feature:lists")
include(":feature:messages")
include(":feature:dashboard")
include(":feature:notifications")
