// M1 feasibility spike. Draws a dot per finger with its ID, to answer U4 in
// docs/deck.md: does SDL3 under X11 report independent touch points?
#include <SDL3/SDL.h>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>

int main(int argc, char** argv) {
    bool mouse = false;
    Uint64 seconds = 0;
    for (int i = 1; i < argc; ++i) {
        if (!std::strcmp(argv[i], "--mouse")) {
            mouse = true;
        } else if (!std::strcmp(argv[i], "--seconds") && i + 1 < argc) {
            seconds = std::strtoull(argv[++i], nullptr, 10);
        } else {
            std::puts("usage: afx_spike_touch [--mouse] [--seconds N]\n"
                      "  --mouse  windowed, mouse acts as one finger, for a desktop check");
            return 2;
        }
    }
    // XWayland can deliver touch too, but U4 is about a real X11 session.
    SDL_SetHint(SDL_HINT_VIDEO_DRIVER, "x11");
    SDL_SetHint(SDL_HINT_TOUCH_MOUSE_EVENTS, "0");
    SDL_Window* window = nullptr;
    SDL_Renderer* renderer = nullptr;
    if (!SDL_Init(SDL_INIT_VIDEO) ||
        !SDL_CreateWindowAndRenderer("afx touch spike", 1280, 720, mouse ? 0 : SDL_WINDOW_FULLSCREEN, &window,
                                     &renderer)) {
        std::printf("SDL: %s\n", SDL_GetError());
        return 1;
    }
    // SDL 3.2 loses the mouse touch device if this is set before video starts.
    SDL_SetHint(SDL_HINT_MOUSE_TOUCH_EVENTS, mouse ? "1" : "0");
    SDL_SetRenderVSync(renderer, 1);
    const char* session = SDL_getenv("XDG_SESSION_TYPE");
    std::printf("video_driver=%s session=%s renderer=%s\n", SDL_GetCurrentVideoDriver(),
                session ? session : "unknown", SDL_GetRendererName(renderer));
    int devices = 0;
    SDL_TouchID* touch = SDL_GetTouchDevices(&devices);
    for (int i = 0; i < devices; ++i)
        std::printf("touch_device id=%llu type=%d name=%s\n", static_cast<unsigned long long>(touch[i]),
                    static_cast<int>(SDL_GetTouchDeviceType(touch[i])), SDL_GetTouchDeviceName(touch[i]));
    SDL_free(touch);
    if (!devices)
        std::puts("touch_device none listed yet; X11 may only list it after the first touch");
    std::fflush(stdout);

    std::map<SDL_FingerID, SDL_FPoint> fingers;
    size_t most = 0;
    unsigned touches = 0, cancelled = 0;
    const Uint64 start = SDL_GetTicks();
    for (bool running = true; running && (!seconds || SDL_GetTicks() - start < seconds * 1000);) {
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            const auto id = event.tfinger.fingerID;
            switch (event.type) {
            case SDL_EVENT_QUIT:
                running = false;
                break;
            case SDL_EVENT_KEY_DOWN:
                running = running && event.key.key != SDLK_ESCAPE;
                break;
            case SDL_EVENT_FINGER_DOWN:
                ++touches;
                fingers[id] = {event.tfinger.x, event.tfinger.y};
                most = std::max(most, fingers.size());
                std::printf("down id=%llu x=%.3f y=%.3f held=%zu\n", static_cast<unsigned long long>(id),
                            static_cast<double>(event.tfinger.x), static_cast<double>(event.tfinger.y),
                            fingers.size());
                break;
            case SDL_EVENT_FINGER_MOTION:
                fingers[id] = {event.tfinger.x, event.tfinger.y};
                break;
            case SDL_EVENT_FINGER_CANCELED:
                ++cancelled;
                [[fallthrough]];
            case SDL_EVENT_FINGER_UP:
                fingers.erase(id);
                std::printf("up   id=%llu held=%zu\n", static_cast<unsigned long long>(id), fingers.size());
                break;
            default:
                break;
            }
        }

        int width = 0, height = 0;
        SDL_GetRenderOutputSize(renderer, &width, &height);
        SDL_SetRenderDrawColor(renderer, 12, 14, 16, 255);
        SDL_RenderClear(renderer);
        for (const auto& [id, at] : fingers) {
            const float x = at.x * static_cast<float>(width), y = at.y * static_cast<float>(height);
            constexpr float radius = 40;
            SDL_SetRenderDrawColor(renderer, 255, 176, 65, 255);
            for (float dy = -radius; dy <= radius; ++dy) {
                const float half = SDL_sqrtf(radius * radius - dy * dy);
                SDL_RenderLine(renderer, x - half, y + dy, x + half, y + dy);
            }
            SDL_SetRenderDrawColor(renderer, 255, 255, 255, 255);
            SDL_SetRenderScale(renderer, 2, 2);
            SDL_RenderDebugTextFormat(renderer, (x - 40) / 2, (y - radius - 24) / 2, "id %llu",
                                      static_cast<unsigned long long>(id));
            SDL_SetRenderScale(renderer, 1, 1);
        }
        SDL_SetRenderDrawColor(renderer, 255, 255, 255, 255);
        SDL_SetRenderScale(renderer, 2, 2);
        SDL_RenderDebugTextFormat(renderer, 8, 8, "fingers %zu   most at once %zu   Esc or Ctrl-C to quit",
                                  fingers.size(), most);
        SDL_SetRenderScale(renderer, 1, 1);
        SDL_RenderPresent(renderer);
        std::fflush(stdout);
        SDL_Delay(4);
    }
    std::printf("result most_at_once=%zu touches=%u cancelled=%u still_held=%zu\n", most, touches, cancelled,
                fingers.size());
    SDL_Quit();
    return 0;
}
